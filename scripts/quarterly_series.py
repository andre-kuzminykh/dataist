"""Собственные расчёты квартального отчёта по открытым данным.

Вызывается из scripts/quarterly.py series. Каждый ряд скачивается заново и считается одинаково
из квартала в квартал, поэтому числа отчёта с пометкой «расчёт» можно повторить одной командой:

  capex      капитальные вложения Microsoft, Alphabet, Amazon и Meta против операционного потока (SEC)
  btos       доля фирм США, которые используют ИИ: последняя волна и средние по отраслям (Бюро переписи)
  preprints  доля препринтов, где авторы сообщают о помощи ИИ (Epoch AI)
  open_gap   разрыв лучшей закрытой и лучшей открытой модели по индексу ECI (Epoch AI)
  courts     решения судов, в которых нашли выдуманные ИИ материалы (база Дамьена Шарлотена)
  young      занятость молодых в профессиях под сильным влиянием ИИ (Стэнфорд и ADP)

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
}
# Amazon отчитывается о вложениях другой строкой, поэтому строки перечислены по порядку предпочтения
PPE, PRODUCTIVE = "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"
FIRMS = {"Microsoft": ("0000789019", [PPE]), "Alphabet": ("0001652044", [PPE]),
         "Amazon": ("0001018724", [PRODUCTIVE, PPE]), "Meta": ("0001326801", [PPE, PRODUCTIVE])}
CASH = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
SECTORS = {"23": "construction", "31": "manufacturing", "42": "wholesale", "44": "retail", "48": "transport",
           "51": "information", "52": "finance", "54": "professional", "61": "education", "62": "health", "72": "hotels_food"}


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
    spent = [three_months(f, tags) for f, (_, tags) in zip(raw, FIRMS.values())]
    earned = [three_months(f, CASH) for f in raw]
    limit = Q.quarter_range(q)[1].isoformat()
    ends = sorted(e for e in set.intersection(*(set(x) for x in spent + earned)) if e <= limit)
    table = {}
    for e in ends:
        c, o = sum(x[e] for x in spent), sum(x[e] for x in earned)
        table[e] = {"capex": round(c / 1e9, 2), "cash": round(o / 1e9, 2), "ratio": round(100 * c / o, 2)}
    return {"quarters": {e: table[e] for e in ends[-5:]}, "quarters_seen": len(ends),
            "above_cash": [e for e in ends if table[e]["ratio"] > 100]}


def btos(q: str) -> dict:
    """Ответ «да» на вопрос об ИИ: средние четырёх последних волн и четырёх волн год назад."""
    us, sector = (sheet(get(URLS[k]), "Response Estimates") for k in ("btos_us", "btos_sector"))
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
    for code, name in SECTORS.items():
        d = yes(sector, code)
        out[name] = {"now": mean(d, now), "year_ago": mean(d, ago)}
    return out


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
    return out | {"all": len(data)}


def young(q: str) -> dict:
    """Индекс занятости в верхней по влиянию ИИ пятой части профессий; ноябрь 2022 = 100."""
    with zipfile.ZipFile(io.BytesIO(get(URLS["young"]))) as z:
        data = rows_of(z.read("canaries_age_by_exposure.csv"))
    end = Q.quarter_range(q)[1].isoformat()
    top = {r["observation_date"]: r for r in data if r["exposure_quintile"].startswith("Quintile 5") and r["observation_date"] <= end}
    last = max(top)
    ago = f"{int(last[:4]) - 1}{last[4:]}"
    return {"month": last[:7], "age_22_25": round(float(top[last]["Early Career 1 (22-25)"]), 2),
            "age_22_25_year_ago": round(float(top[ago]["Early Career 1 (22-25)"]), 2)}


SERIES = {"capex": capex, "btos": btos, "preprints": preprints, "open_gap": open_gap, "courts": courts, "young": young}


def compute(q: str) -> dict:
    def one(name: str):
        try:
            return SERIES[name](q)
        except Exception as e:  # один закрытый сайт не должен срывать весь пересчёт
            return {"error": f"{type(e).__name__}: {e}"[:200]}
    with ThreadPoolExecutor(6) as pool:
        return dict(zip(SERIES, pool.map(one, SERIES)))
