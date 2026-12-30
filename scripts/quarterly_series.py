"""Собственные расчёты квартального отчёта по открытым данным.

Вызывается из scripts/quarterly.py series. Каждый ряд скачивается заново и считается одинаково
из квартала в квартал, поэтому числа отчёта с пометкой «расчёт» можно повторить одной командой:

  capex      капитальные вложения Microsoft, Alphabet, Amazon и Meta против операционного потока (SEC)
  btos       доля фирм США, которые используют ИИ: последняя волна и средние по отраслям (Бюро переписи)
  preprints  доля препринтов, где авторы сообщают о помощи ИИ (Epoch AI)
  open_gap   разрыв лучшей закрытой и лучшей открытой модели по индексу ECI (Epoch AI)
  courts     решения судов, в которых нашли выдуманные ИИ материалы (база Дамьена Шарлотена)
  young      занятость в профессиях под сильным влиянием ИИ по возрастам (Стэнфорд и ADP)
  arxiv      сколько работ arXiv получает за месяц, с 1991 года (arXiv)
  horizon    длина задач, с которыми модели справляются через раз (METR)
  eu_firms   доля фирм с ИИ по странам Европы (Евростат)
  eu_people  доля людей, которые пользуются ИИ, по возрастам в ЕС (Евростат)
  nvda       цена акции Nvidia по дням квартала (FinancialContent)

Из первых значений считаются числа реестра, из длинных списков страница рисует графики.
Недоступный источник не останавливает остальные: его ряд остаётся с пометкой error.
"""
from __future__ import annotations

import csv
import datetime as dt
import html
import io
import json
import re
import subprocess
import zipfile
from concurrent.futures import ThreadPoolExecutor

import quarterly as Q

SEC = "https://data.sec.gov/api/xbrl/companyfacts/CIK{}.json"
URLS = {
    "btos_us": "https://www.census.gov/hfp/btos/downloads/National.xlsx",
    "btos_sector": "https://www.census.gov/hfp/btos/downloads/Sector.xlsx",
    "preprints": "https://epoch.ai/data/ai_research_use_monthly.csv",
    "open_gap": "https://epoch.ai/data/eci_scores.csv",
    "courts": "https://www.damiencharlotin.com/hallucinations/hallucinations/download.csv",
    "young": "https://storage.googleapis.com/aviary-del-public/release_memos/latest/downloads/"
             "canaries_age_by_exposure_results.zip",
    "arxiv": "https://arxiv.org/stats/get_monthly_submissions",
    # METR выкладывает данные каждого графика отдельным файлом; адрес берётся со страницы очередного обзора
    "horizon": "https://metr.org/assets/images/q4-2026-capability-update/cad6b5d98261f80c.json",
    "eu_firms": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits"
                "?format=JSON&sizeclas=GE10&ai_tech=ANY&unit=PC_ENT",
    "eu_people": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ai_iaiu"
                 "?format=JSON&geo=EU27_2020&unit=PC_IND&indic_is=I_IUAI",
    "nvda": "https://www.financialcontent.com/quote/NQ%3ANVDA/historical",
}
# Amazon отчитывается о вложениях другой строкой, поэтому строки перечислены по порядку предпочтения
PPE, PRODUCTIVE = "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"
SPARE = ["PaymentsForProceedsFromProductiveAssets"]  # только если остальных строк нет: так Amazon отметила второй квартал 2017 года
FIRMS = {"Microsoft": ("0000789019", [PPE]), "Alphabet": ("0001652044", [PPE]),
         "Amazon": ("0001018724", [PRODUCTIVE, PPE]), "Meta": ("0001326801", [PPE, PRODUCTIVE])}
CASH = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
SECTORS = {"23": "construction", "31": "manufacturing", "42": "wholesale", "44": "retail", "48": "transport",
           "51": "information", "52": "finance", "54": "professional", "61": "education", "62": "health", "72": "hotels_food"}
# для карты отраслей нужны и остальные, у которых ответов хватило во всех волнах
MORE_SECTORS = {"11": "farming", "21": "mining", "22": "utilities", "53": "real_estate", "55": "management", "56": "support",
                "71": "arts", "81": "other"}
AGES = {"age_22_25": "Early Career 1 (22-25)", "age_26_30": "Early Career 2 (26-30)", "age_31_34": "Developing (31-34)",
        "age_35_40": "Mid-Career 1 (35-40)", "age_41_49": "Mid-Career 2 (41-49)", "age_50": "Senior (50+)"}


def get(url: str) -> bytes:
    r = subprocess.run(["curl", "-sSL", "--compressed", "--fail", "-m", "90", "--retry", "2",
                        "-A", "Mozilla/5.0 (compatible; open-data-check/1.0)", url], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "ignore").strip() or f"curl {r.returncode}")
    return r.stdout


def rows_of(data: bytes) -> list[dict]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def sheet(data: bytes, name: str) -> list[list[str]]:
    """Лист xlsx как строки ячеек. У файлов Бюро переписи нет объединённых ячеек и формул."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = re.findall(r'<sheet [^>]*name="([^"]+)"', z.read("xl/workbook.xml").decode())
        xml = z.read(f"xl/worksheets/sheet{names.index(name) + 1}.xml").decode()
    out = []
    for row in re.findall(r"(?s)<row [^>]*>(.*?)</row>", xml):
        cells = []
        for body in re.findall(r"(?s)<c [^>]*?(?:/>|>(.*?)</c>)", row):
            m = re.search(r"(?s)<v>(.*?)</v>|<t[^>]*>(.*?)</t>", body)
            cells.append(html.unescape((m.group(1) or m.group(2) or "") if m else ""))
        out.append(cells)
    return out


# ── ряды ─────────────────────────────────────────────────────────────────────

def three_months(facts: dict, tags: list[str]) -> dict[str, int]:
    """Конец квартала → значение за три месяца: прямое или разность накопленных с начала года."""
    spans: dict[tuple[str, str], tuple[int, str]] = {}
    for tag in tags:
        for u in facts.get(tag, {}).get("units", {}).get("USD", []):
            key = (u.get("start"), u["end"])
            if key[0] and (key not in spans or u["filed"] >= spans[key][1]):
                spans[key] = (u["val"], u["filed"])
    days = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
    out = {e: v for (s, e), (v, _) in spans.items() if 80 <= days(s, e) <= 100}
    for (s, e), (v, _) in spans.items():
        if e not in out and days(s, e) > 100:
            for (s2, e2), (v2, _) in spans.items():
                if s2 == s and 80 <= days(e2, e) <= 100:
                    out[e] = v - v2
    return out


def capex(q: str) -> dict:
    """Пять последних кварталов, за которые отчитались все четыре компании."""
    with ThreadPoolExecutor(4) as pool:
        raw = list(pool.map(lambda f: json.loads(get(SEC.format(f[0])))["facts"]["us-gaap"], FIRMS.values()))
    spent = [three_months(f, SPARE) | three_months(f, tags) for f, (_, tags) in zip(raw, FIRMS.values())]
    earned = [three_months(f, CASH) for f in raw]
    limit = Q.quarter_range(q)[1].isoformat()
    ends = sorted(e for e in set.intersection(*(set(x) for x in spent + earned)) if e <= limit)
    table = {}
    for e in ends:
        c, o = sum(x[e] for x in spent), sum(x[e] for x in earned)
        table[e] = {"capex": round(c / 1e9, 2), "cash": round(o / 1e9, 2), "ratio": round(100 * c / o, 2)}
    return {"quarters": {e: table[e] for e in ends[-5:]}, "quarters_seen": len(ends),
            "above_cash": [e for e in ends if table[e]["ratio"] > 100],
            "all": [[e, round(table[e]["capex"], 1), round(table[e]["cash"], 1)] for e in ends]}


def btos(q: str) -> dict:
    """Ответ «да» на вопрос об ИИ: средние четырёх последних волн и четырёх волн год назад."""
    raw = get(URLS["btos_us"])
    us, sector = sheet(raw, "Response Estimates"), sheet(get(URLS["btos_sector"]), "Response Estimates")
    year, n = int(q[:4]), int(q[5])
    head = us[0]
    waves = sorted(c for c in head if re.fullmatch(r"20\d{4}", c))
    num = lambda s: float(s[:-1]) if re.fullmatch(r"[\d.]+%", s or "") else None

    def yes(rows: list[list[str]], code: str | None) -> dict[str, float]:
        k = 0 if code is None else 1
        for r in rows[1:]:
            if len(r) > k + 3 and r[k] == "7" and r[k + 3] == "Yes" and (code is None or r[0] == code):
                return {w: num(r[rows[0].index(w)]) for w in waves if num(r[rows[0].index(w)]) is not None}
        return {}

    total = yes(us, None)
    ready = [w for w in sorted(total) if w <= f"{year}{round(6.5 * n):02d}"]  # в году 26 волн, берём вышедшие к концу квартала
    now = ready[-4:]
    ago = [f"{int(w[:4]) - 1}{w[4:]}" for w in now]
    if not all(w in total for w in ago):  # до ноября 2025 года вопрос звучал иначе
        ago = ready[:4]
    mean = lambda d, ws: round(sum(d[w] for w in ws) / 4, 2) if all(w in d for w in ws) else None
    out = {"waves": now, "waves_year_ago": ago, "last": total[now[-1]],
           "us": {"now": mean(total, now), "year_ago": mean(total, ago)}}
    by_wave = {"us": [total[w] for w in ready]}
    for code, name in (SECTORS | MORE_SECTORS).items():
        d = yes(sector, code)
        if name in SECTORS.values():
            out[name] = {"now": mean(d, now), "year_ago": mean(d, ago)}
        if all(w in d for w in ready):
            by_wave[name] = [d[w] for w in ready]
    starts = {}  # первый день каждой волны; Excel считает дни с 30 декабря 1899 года
    for r in sheet(raw, "Collection and Reference Dates"):
        for w, day in zip(r, r[1:]):
            if w in ready and day.isdigit():
                starts[w] = (dt.date(1899, 12, 30) + dt.timedelta(int(day))).isoformat()
    return out | {"ready": ready, "starts": [starts[w] for w in ready], "by_wave": by_wave}


def preprints(q: str) -> dict:
    data = rows_of(get(URLS["preprints"]))
    month = max(r["period"] for r in data if r["period"] <= Q.quarter_range(q)[1].isoformat()[:7])
    ago = f"{int(month[:4]) - 1}{month[4:]}"
    out: dict = {"month": month, "year_ago": ago}
    for r in data:
        if not r["subfield"] and r["period"] in (month, ago) and int(r["examined"]):
            a, n = int(r["acknowledged"]), int(r["examined"])
            key = f"{r['source']}_{r['field']}" if r["source"] != "arxiv" else r["field"]
            out.setdefault(key, {})["now" if r["period"] == month else "year_ago"] = {
                "with_ai": a, "all": n, "share": round(100 * a / n, 2)}
    lines: dict = {}
    for r in sorted(data, key=lambda r: r["period"]):
        if not r["subfield"] and r["period"] <= month and int(r["examined"]):
            lines.setdefault(r["field"], {})[r["period"]] = round(100 * int(r["acknowledged"] or 0) / int(r["examined"]), 1)
    first = "2024-01"
    out["from"] = first
    out["monthly"] = {k: [v[m] for m in sorted(v) if m >= first] for k, v in lines.items() if month in v and first in v}
    return out


def open_gap(q: str) -> dict:
    """Разрыв на конец квартала и четырёх предыдущих; недоступные покупателю модели не считаем."""
    data = [(r["date"], float(r["eci"]), r["Display name"], r["Accessibility group"], r["Model accessibility"])
            for r in rows_of(get(URLS["open_gap"])) if r["eci"] and r["date"]]
    out = {}
    for k in range(-4, 1):
        end = Q.quarter_range(Q.shift_quarter(q, k))[1].isoformat()
        closed = max((x[1], x[2]) for x in data if x[0] <= end and x[4] == "API access")
        opened = max((x[1], x[2]) for x in data if x[0] <= end and x[3] == "Open weights")
        out[Q.shift_quarter(q, k)] = {"gap": round(closed[0] - opened[0], 2), "closed": closed[1], "open": opened[1]}
    return out


def courts(q: str) -> dict:
    data, out = rows_of(get(URLS["courts"])), {}
    for k in range(-5, 1):
        a, b = (d.isoformat() for d in Q.quarter_range(Q.shift_quarter(q, k)))
        out[Q.shift_quarter(q, k)] = sum(a <= r["Date"] <= b for r in data)
    end, months = Q.quarter_range(q)[1].isoformat()[:7], []
    month = "2025-01"
    while month <= end:
        months.append(sum(r["Date"].startswith(month) for r in data))
        month = f"{int(month[:4]) + (month[5:] == '12')}-{int(month[5:]) % 12 + 1:02d}"
    return out | {"all": len(data), "from": "2025-01", "monthly": months}


def young(q: str) -> dict:
    """Индекс занятости в верхней по влиянию ИИ пятой части профессий; ноябрь 2022 = 100."""
    with zipfile.ZipFile(io.BytesIO(get(URLS["young"]))) as z:
        data = rows_of(z.read("canaries_age_by_exposure.csv"))
    end = Q.quarter_range(q)[1].isoformat()
    top = {r["observation_date"]: r for r in data if r["exposure_quintile"].startswith("Quintile 5") and r["observation_date"] <= end}
    last = max(top)
    ago = f"{int(last[:4]) - 1}{last[4:]}"
    return {"month": last[:7], "age_22_25": round(float(top[last][AGES["age_22_25"]]), 2),
            "age_22_25_year_ago": round(float(top[ago][AGES["age_22_25"]]), 2), "from": min(top)[:7],
            "monthly": {k: [round(float(top[d][name]), 1) for d in sorted(top)] for k, name in AGES.items()}}


def arxiv(q: str) -> dict:
    data = {r["month"][:7]: int(r["submissions"]) for r in rows_of(get(URLS["arxiv"]))}
    months = [m for m in sorted(data) if m <= Q.quarter_range(q)[1].isoformat()[:7]]
    return {"from": months[0], "to": months[-1], "monthly": [data[m] for m in months]}


def horizon(q: str) -> dict:
    """Длина задачи в минутах, с которой модель справляется через раз, и границы 80%."""
    tables = {t["name"]: t["rows"] for t in json.loads(get(URLS["horizon"]))["panels"][0]["tables"]}
    models = [[r["model"], r["released"], *(round(r[k], 1) for k in ("horizon_minutes", "horizon_minutes_low_80", "horizon_minutes_high_80"))]
              for r in tables["models"]]
    t = tables["frontier trends"][0]
    return {"models": models, "doubling_months": round(t["doubling_months"], 2),
            "best": dict(zip(("name", "released", "minutes", "low", "high"), max(models, key=lambda m: m[2]))),
            "trend": [[t["from"], round(t["horizon_minutes_from"], 1)], [t["to"], round(t["horizon_minutes_to"], 1)]]}


def eurostat(url: str, by: str) -> dict[str, dict[str, float]]:
    """Ответ Евростата: значения лежат одним списком, место в нём задают порядковые номера по всем осям."""
    d = json.loads(get(url))
    ids, size = d["id"], d["size"]
    index = {k: d["dimension"][k]["category"]["index"] for k in ids}
    out: dict = {}
    for key in index[by]:
        for year in index["time"]:
            at = 0
            for k, n in zip(ids, size):
                if k not in (by, "time") and n != 1:
                    raise ValueError(f"лишняя ось {k}")
                at = at * n + (index[k][key] if k == by else index[k][year] if k == "time" else 0)
            if (v := d["value"].get(str(at))) is not None:
                out.setdefault(key, {})[year] = v
    return out


def eu_firms(q: str) -> dict:
    data = eurostat(URLS["eu_firms"], "geo")
    last = max(y for v in data.values() for y in v if y <= q[:4])
    years = sorted({y for v in data.values() for y in v if y <= last})
    return {"years": years, "countries": {k: [v.get(y) for y in years] for k, v in data.items() if last in v}}


def eu_people(q: str) -> dict:
    data = eurostat(URLS["eu_people"], "ind_type")
    ages = ["Y16_24", "Y25_34", "Y35_44", "Y45_54", "Y55_64", "Y65_74"]
    years = [y for y in sorted(data[ages[0]]) if y <= q[:4]][-2:]
    return {"years": years, "ages": {a: [round(data[a][y], 1) for y in years] for a in ages}}


def nvda(q: str) -> dict:
    """Цена на закрытии: последний день прошлого квартала и все дни этого."""
    source = get(URLS["nvda"]).decode("utf-8", "ignore")
    days = {}
    for row in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", source):
        cells = [re.sub(r"<[^>]+>|\s", "", c) for c in re.findall(r"(?s)<td[^>]*>(.*?)</td>", row)]
        if len(cells) > 5 and (m := re.fullmatch(r"(\d+)/(\d+)/(\d{4})", cells[0])):
            days[f"{m[3]}-{int(m[1]):02d}-{int(m[2]):02d}"] = float(cells[4])
    a, b = (d.isoformat() for d in Q.quarter_range(q))
    before = max(d for d in days if d < a)
    return {"days": [[d, days[d]] for d in sorted(days) if before <= d <= b]}


SERIES = {"capex": capex, "btos": btos, "preprints": preprints, "open_gap": open_gap, "courts": courts, "young": young,
          "arxiv": arxiv, "horizon": horizon, "eu_firms": eu_firms, "eu_people": eu_people, "nvda": nvda}


def compute(q: str) -> dict:
    def one(name: str):
        try:
            return SERIES[name](q)
        except Exception as e:  # один закрытый сайт не должен срывать весь пересчёт
            return {"error": f"{type(e).__name__}: {e}"[:200]}
    with ThreadPoolExecutor(len(SERIES)) as pool:
        return dict(zip(SERIES, pool.map(one, SERIES)))
