#!/usr/bin/env python3
"""Квартальный отчёт «Датаиста»: замер повестки, проверка чисел, сборка страниц.

Содержимое выпуска лежит отдельно от вёрстки, в quarterly/<квартал>/:
* report.ru.md, report.en.md — текст; число в нём — ссылка на реестр: [57,8%](c:ramp);
* voice.ru.md     — речь: пять роликов до трёх минут, числа словами, но с теми же ссылками;
* posts.md        — посты для Telegram, LinkedIn и X;
* claims.json     — реестр чисел: источник, дословная цитата, вид доказательства;
* charts.json     — графики: вид, подписи на двух языках, откуда брать числа (реестр или series.json);
* forecasts.json  — прогнозы с датой, правилом проверки и вероятностью;
* pulse.json      — доли тем в новостях «Датаиста» за квартал;
* series.json     — собственные расчёты по открытым данным (SEC, Бюро переписи США, Epoch AI и другие).
Показатели, которые сравниваются от выпуска к выпуску, — quarterly/indicators.json,
словарь тем — quarterly/taxonomy.json, ручная разметка для сверки — quarterly/labels/.

Команды:
  pulse 2026Q4             посчитать доли тем (с --apply — записать pulse.json)
  series 2026Q4            скачать открытые данные и пересчитать ряды (с --apply — записать series.json)
  accuracy                 сверить разметку тем с ручными выборками
  gaps 2026Q4              о чём новости квартала писали часто, а отчёт молчит
  check 2026Q4             критерии приёмки: объём, реестр, доли источников, стиль, RU=EN, как читается и как звучит
  check 2026Q4 --online    то же + открыть каждый источник и найти в нём цитату
  build 2026Q4             собрать страницы RU и EN и тексты озвучки (с --apply — записать и обновить index.json)
  preview 2026Q4 папка     сложить обе страницы по одному файлу: открыть с диска или показать до публикации
  new 2027Q1               завести папку следующего выпуска (с --apply — записать)

Без --apply ничего не меняется. Нужен только Python 3.10+; для --online ещё curl и pdftotext.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import html
import json
import operator
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True  # чтобы сборка не оставляла __pycache__ в репозитории
ROOT = Path(__file__).resolve().parent.parent
QROOT = ROOT / "quarterly"
NEWS = ROOT / "news"
SITE = "https://dataist.ai"
GRADES = {"doc": "документ", "measure": "замер", "claim": "заявление"}


# ── общее ────────────────────────────────────────────────────────────────────

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def quarter_range(q: str) -> tuple[dt.date, dt.date]:
    m = re.fullmatch(r"(\d{4})Q([1-4])", q)
    if not m:
        sys.exit(f"Квартал пишется как 2026Q4, а не «{q}»")
    year, n = int(m.group(1)), int(m.group(2))
    start = dt.date(year, 3 * n - 2, 1)
    end = dt.date(year + (n == 4), 1 if n == 4 else 3 * n + 1, 1) - dt.timedelta(days=1)
    return start, end


def news_range(q: str) -> tuple[dt.date, dt.date]:
    """Дни, новости за которые считает выпуск: с начала квартала до даты отчёта в шапке. Даты ещё нет — до конца квартала."""
    start, end = quarter_range(q)
    report = QROOT / q / "report.ru.md"
    day = load_report(q, "ru")[0].get("published", "")[:10] if report.exists() else ""
    return start, min(end, dt.date.fromisoformat(day)) if day else end


def shift_quarter(q: str, by: int) -> str:
    year, n = int(q[:4]), int(q[5]) - 1 + by
    return f"{year + n // 4}Q{n % 4 + 1}"


def quarters_ready() -> list[str]:
    return sorted(p.name for p in QROOT.iterdir() if re.fullmatch(r"\d{4}Q[1-4]", p.name))


# ── замер повестки ───────────────────────────────────────────────────────────

class Themes:
    """Правила из taxonomy.json: у новости одна главная тема — с наибольшей суммой весов."""

    def __init__(self) -> None:
        raw = read_json(QROOT / "taxonomy.json")
        self.meta = raw["themes"]
        self.order = [t["key"] for t in self.meta]
        self.letter = {t["key"]: t["letter"] for t in self.meta}
        self.title_weight = raw["title_weight"]
        self.default = raw["default"]
        self.rules = {t["key"]: [(w, re.compile(r"\b(?:" + p + ")", re.I)) for w, p in t["rules"]]
                      for t in self.meta}

    def primary(self, title: str, teaser: str) -> str:
        best, best_score = self.default, 0
        for key in self.order:
            score = sum(w * ((self.title_weight if p.search(title) else 0) + (1 if p.search(teaser) else 0))
                        for w, p in self.rules[key])
            if score > best_score:
                best, best_score = key, score
        return best


def news_items(start: dt.date, end: dt.date) -> list[dict]:
    """Русские карточки новостей за период, старые первыми."""
    a, b = start.isoformat(), end.isoformat()
    items = [x for x in read_json(NEWS / "index.json") if a <= x["date"] <= b]
    return sorted(items, key=lambda x: (x["published_at"], x["slug"]))


def news_numbers() -> dict[str, tuple[int, str]]:
    """slug русской новости → (короткий номер, slug английской)."""
    out = {}
    for num, link in read_json(ROOT / "shortlinks" / "registry.json")["links"].items():
        if link.get("section") == "news":
            ru = (link.get("ru") or "").strip("/").split("/")[-1]
            en = (link.get("en") or "").strip("/").split("/")[-1]
            out[ru] = (int(num), en)
    return out


def domain(url: str) -> str:
    host = re.sub(r"^https?://", "", url or "").split("/")[0]
    return re.sub(r"^(www|the)\.", "", host)


def shares(items: list[dict], themes: Themes) -> dict:
    c = collections.Counter(themes.primary(x["title"], x["teaser"]) for x in items)
    n = len(items)
    return {"items": n, "count": {k: c[k] for k in themes.order},
            "share": {k: round(100 * c[k] / n, 1) if n else 0 for k in themes.order}}


def make_pulse(q: str) -> dict:
    themes = Themes()
    start, end = news_range(q)
    items = news_items(start, end)
    if not items:
        sys.exit(f"В news/index.json нет новостей за {q}")
    first = min(x["date"] for x in read_json(NEWS / "index.json"))
    months, cur = {}, dt.date(start.year, start.month, 1)
    prev = cur - dt.timedelta(days=1)
    # месяц перед кварталом нужен как точка отсчёта, но только если он прочитан целиком
    if first <= prev.replace(day=1).isoformat():
        months[prev.isoformat()[:7]] = shares(news_items(prev.replace(day=1), prev), themes)
    for i in range(3):
        a = dt.date(start.year, start.month + i, 1)
        b = min(end, (a + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1))
        chunk = news_items(a, b)
        if chunk:
            months[a.isoformat()[:7]] = shares(chunk, themes)
    return {
        "quarter": q,
        "from": items[0]["date"],
        "to": items[-1]["date"],
        "sources": len({domain(x["source"]) for x in items}),
        "total": shares(items, themes),
        "months": months,
        "accuracy": accuracy_of(control_sample(q), themes),
    }


def pulse_dots(q: str, lang: str) -> list[list]:
    """Точки для графика: [номер, день квартала, тема, заголовок]."""
    themes, numbers = Themes(), news_numbers()
    start, end = news_range(q)
    out = []
    for x in news_items(start, end):
        num, en = numbers.get(x["slug"], (0, ""))
        title = html.unescape(x["title"])
        if lang == "en" and en:
            meta = NEWS / en / "meta.json"
            if meta.exists():
                title = read_json(meta).get("title", title)
        day = (dt.date.fromisoformat(x["date"]) - start).days
        out.append([num, day, themes.order.index(themes.primary(x["title"], x["teaser"])), title])
    return out


def control_sample(q: str) -> str:
    """Самая новая контрольная выборка из размеченных к этому кварталу: новую делаем раз в год."""
    names = [p.stem for p in (QROOT / "labels").glob("*-control.json") if p.stem <= f"{q}-control"]
    return max(names) if names else sys.exit("В quarterly/labels нет контрольной выборки: точность тем измерить не на чем")


def accuracy_of(name: str, themes: Themes | None = None) -> dict:
    path = QROOT / "labels" / f"{name}.json"
    themes = themes or Themes()
    index = {x["slug"]: x for x in read_json(NEWS / "index.json")}
    strict = accept = n = 0
    misses = []
    for slug, letters in read_json(path)["items"]:
        x = index.get(slug)
        if not x:
            continue
        n += 1
        got = themes.letter[themes.primary(x["title"], x["teaser"])]
        strict += got == letters[0]
        accept += got in letters
        if got not in letters:
            misses.append((letters, got, x["title"]))
    return {"sample": name, "items": n, "strict": round(100 * strict / n), "accept": round(100 * accept / n), "misses": len(misses)}


def cmd_pulse(args) -> int:
    pulse = make_pulse(args.quarter)
    themes = Themes()
    cols = list(pulse["months"])
    print(f"{args.quarter}: {pulse['total']['items']} новостей, источников {pulse['sources']}, "
          f"{pulse['from']} — {pulse['to']}\n")
    print("тема".ljust(28) + "квартал".rjust(9) + "".join(c.rjust(10) for c in cols))
    for t in themes.meta:
        print(t["ru"].ljust(28) + f"{pulse['total']['share'][t['key']]:.1f}%".rjust(9)
              + "".join(f"{pulse['months'][c]['share'][t['key']]:.1f}%".rjust(10) for c in cols))
    path = QROOT / args.quarter / "pulse.json"
    if args.apply:
        path.parent.mkdir(exist_ok=True)
        write_json(path, pulse)
        print(f"\nЗаписано: {path.relative_to(ROOT)}")
    else:
        same = path.exists() and read_json(path) == pulse
        print("\npulse.json " + ("совпадает" if same else "отличается или ещё не записан (нужен --apply)"))
    return 0


def cmd_series(args) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import quarterly_series
    path = QROOT / args.quarter / "series.json"
    got = quarterly_series.compute(args.quarter)
    old = read_json(path)["series"] if path.exists() else {}
    print(re.sub(r"\[[^\[\]{}]{160,}\]", "[…]", json.dumps(got, ensure_ascii=False, indent=1)))
    failed = [k for k, v in got.items() if "error" in v]
    print()
    for name, value in got.items():
        state = "источник не ответил" if name in failed else "совпадает" if old.get(name) == value else "новое" if name not in old else "изменилось"
        print(f"  {name:<10} {state}")
    if args.apply:
        merged = {k: old.get(k, v) if k in failed else v for k, v in got.items()}
        path.parent.mkdir(exist_ok=True)
        write_json(path, {"quarter": args.quarter, "computed": dt.date.today().isoformat(), "series": merged})
        print(f"\nЗаписано: {path.relative_to(ROOT)}")
    return 1 if failed else 0


def cmd_accuracy(args) -> int:
    for path in sorted((QROOT / "labels").glob("*.json")):
        a = accuracy_of(path.stem)
        print(f"{path.stem:<18} {a['items']:>4} новостей   главная тема угадана {a['strict']}%   "
              f"тема допустима {a['accept']}%   — {read_json(path)['role']}")
    return 0


def cmd_gaps(args) -> int:
    """Подсказка редактору: каждое имя из списка либо добавить, либо записать в acceptance.md, почему не вошло."""
    items, themes, numbers = news_items(*news_range(args.quarter)), Themes(), news_numbers()
    src = QROOT / args.quarter
    said = "".join((src / name).read_text(encoding="utf-8") for name in ("report.ru.md", "charts.json"))
    linked = {int(n) for n in re.findall(r"\(n:(\d+)\)", said)}
    news, links, names = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for x in items:
        key = themes.primary(x["title"], x["teaser"])
        news[key] += 1
        links[key] += numbers.get(x["slug"], (0, ""))[0] in linked
        for name in set(re.findall(r"[A-Z][A-Za-z0-9.-]*[A-Za-z0-9]", x["title"])):
            names[name].append(x["title"])
    print("тема".ljust(28) + "новостей".rjust(9) + "ссылок в отчёте".rjust(17))
    for t in themes.meta:
        print(t["ru"].ljust(28) + str(news[t["key"]]).rjust(9) + str(links[t["key"]]).rjust(17))
    print(f"\nИмена из {args.least} и больше заголовков, которых в отчёте нет:")
    for name, titles in sorted(names.items(), key=lambda kv: -len(kv[1])):
        if len(titles) >= args.least and not re.search(rf"(?<!\w){re.escape(name)}(?!\w)", said):
            print(f"  {len(titles):>3}  {name:<16} {html.unescape(titles[-1])[:110]}")
    return 0


# ── текст выпуска ────────────────────────────────────────────────────────────

LINK = re.compile(r"\[([^\]\[]+)\]\(([^)\s]+)\)")


def load_report(q: str, lang: str) -> tuple[dict, str]:
    """Шапка (ключ: значение) и тело Markdown."""
    src = (QROOT / q / f"report.{lang}.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", src, re.S)
    if not m:
        sys.exit(f"report.{lang}.md: нет шапки ---")
    front = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            front[k.strip()] = v.strip()
    return front, src[m.end():]


def visible_text(body: str) -> str:
    """Текст, который видит читатель: без служебных блоков, отметок в клетках и адресов ссылок."""
    body = re.sub(r"^::: matrix\b.*?^:::$", lambda m: re.sub(r"\| [-+~?](?= )", "|", m.group(0)), body, flags=re.S | re.M)
    body = re.sub(r"^:::.*$", "", body, flags=re.M)
    body = LINK.sub(r"\1", body)
    body = re.sub(r"\{#[\w-]+\}", "", body)
    body = re.sub(r"^#+\s*|^[-*]\s+|^\d+\.\s+", "", body, flags=re.M)
    body = body.replace("**", "").replace("`", "")
    return re.sub(r"\n{2,}", "\n", body).strip()


def digits(s: str) -> str:
    """Число без оформления, чтобы сравнивать «57,8%», «57.8 %» и «57,8 процента»."""
    s = s.replace("\u00a0", "").replace("\u202f", "").replace(" ", "")
    s = re.sub(r"(?<=\d),(?=\d{3}(\D|$))", "", s)
    return "|".join(x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", s))


# ── критерии приёмки ─────────────────────────────────────────────────────────

class Report:
    """Список проверок: каждая — «выполнено / нет» и чем подтверждается."""

    def __init__(self) -> None:
        self.rows: list[tuple[bool, str, str]] = []

    def add(self, ok: bool, what: str, fact: str = "") -> None:
        self.rows.append((bool(ok), what, fact))

    def show(self) -> int:
        for ok, what, fact in self.rows:
            print(f"{'  ok ' if ok else ' НЕТ '} {what}" + (f" — {fact}" if fact else ""))
        bad = sum(not r[0] for r in self.rows)
        print(f"\n{len(self.rows) - bad} из {len(self.rows)} критериев выполнено")
        return 1 if bad else 0


def named_numbers(ids: set[str], claims: dict) -> set[str]:
    """Все числа, которые названы в этих записях реестра: в значении, пояснении, цитате и расчёте."""
    fields = ("show_ru", "show_en", "value", "what_ru", "what_en", "quote", "math_ru", "math_en")
    return {n for c in ids if c in claims for f in fields for n in digits(str(claims[c].get(f, ""))).split("|")}


def chart_ids(spec: dict) -> set[str]:
    """Записи реестра, на которых стоит график: в полях, в ссылках подписей, в правилах fill и в списке claims."""
    text = json.dumps(spec, ensure_ascii=False)
    out = {c for c in re.findall(r'"(?:claim\w*|from|to|minutes|n)":\s*"([\w-]+)"', text) if not re.match(r"\d{4}-", c)}
    out |= set(re.findall(r"\]\(c:([\w-]+)\)", text))
    out |= {t for rule in spec.get("fill", {}).values() for t in rule.split() if re.match(r"[a-z][\w-]*$", t)}
    return out | set(spec.get("claims", []))


def captions(node, key: str = ""):
    """Все подписи графика на обоих языках, кроме делений шкалы: они ничего не утверждают."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k != "ticks":
                yield from captions(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from captions(v, key)
    elif isinstance(node, str) and re.search(r"(^|_)(ru|en)$", key):
        yield node


def wrong_units(spec: dict, claims: dict) -> list[str]:
    """График из фигурок: их столько, сколько в реестре (в тысячах при scale 1000), а доля цвета равна проценту в подписи."""
    out = []
    for g in spec.get("groups", []) if spec.get("type") == "units" else []:
        cells = [n for _, n in g["cells"]]
        for c in chart_ids(g) & set(claims) if cells else ():
            v, share = claims[c]["value"], "%" in claims[c]["show_en"]
            if not (any(round(100 * n / sum(cells)) == round(v) for n in cells) if share else sum(cells) == round(v / spec.get("scale", 1))):
                out.append(f"фигурки {cells}, а в записи {c} {claims[c]['show_ru']}")
    return out


def unlinked_numbers(body: str, allow: list[str], known: set[str] = frozenset()) -> list[str]:
    """Числа в тексте, которые не ведут в реестр, не разрешены списком allow и не названы в записях known."""
    text = LINK.sub(" ", re.sub(r"^:::.*$", "", body, flags=re.M))
    text = re.sub(r"\{#[\w-]+\}", "", text)
    text = re.sub(r"^\d+\.\s+", "", text, flags=re.M)
    for pattern in allow:
        text = re.sub(pattern, " ", text)
    out = []
    for m in re.finditer(r"\d[\d\u00a0 ]*(?:[.,]\d+)?\s?%?", text):
        if digits(m.group(0)) not in known:
            out.append(text[max(0, m.start() - 25):m.end() + 15].replace("\n", " ").strip())
    return out


def reading(front: dict, body: str) -> dict:
    """Насколько легко читать текст. Таблицы, даты, графики и заголовки не в счёт."""
    body = re.sub(r"^::: (?:table|matrix|dates)\b.*?^:::$", "", body, flags=re.S | re.M)
    body = re.sub(r"^(?::::|#).*$", "", body, flags=re.M)
    paras = [re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", p.strip()) for p in re.split(r"\n\s*\n|\n(?=[-*]\s|\d+\.\s)", body) if p.strip()]
    text = [visible_text(p) for p in paras]
    words = [len(s.split()) for t in text for s in re.split(r"(?<=[.!?…])\s+(?=[«“А-ЯЁA-Z0-9])", t)]
    return {
        "paragraph_chars": max(map(len, text)),
        "paragraph_numbers": max(p.count("](c:") for p in paras),
        "sentence_words": max(words),
        "sentence_words_mean": round(sum(words) / len(words), 1),
        "dashes_per_1000": round(1000 * sum(t.count("—") for t in text) / sum(map(len, text)), 1),
        "bold_leads_share": round(100 * sum(p.startswith("**") for p in paras) / len(paras)),
        "deck_chars": len(visible_text(front["sub"])),
    }


def cmd_check(args) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import quarterly_voice
    q = args.quarter
    rules = read_json(QROOT / "acceptance.json")
    lim, claims = rules["limits"], read_json(QROOT / q / "claims.json")["claims"]
    out, fronts, bodies, used = Report(), {}, {}, {}
    for lang in ("ru", "en"):
        front, body = load_report(q, lang)
        fronts[lang], bodies[lang] = front, body
        body = front["sub"] + "\n\n" + body  # подводка — часть текста, её числа проверяются вместе с ним
        used[lang] = [(t, u[2:]) for t, u in LINK.findall(body) if u.startswith("c:")]
    ru = bodies["ru"]

    # объём и состав
    size = len(visible_text(ru))
    out.add(lim["chars"][0] <= size <= lim["chars"][1], f"объём текста {lim['chars'][0]}–{lim['chars'][1]} знаков", f"{size}")
    lead = re.search(r"^::: summary.*?\n(.*?)\n:::", ru, re.S | re.M)
    lead_size = len(visible_text(lead.group(1))) if lead else 0
    out.add(0 < lead_size <= lim["summary_chars"], f"главный вывод не длиннее {lim['summary_chars']} знаков", f"{lead_size}")
    ids = {lang: re.findall(r"^## .*\{#([\w-]+)\}", bodies[lang], re.M) for lang in bodies}
    missing = [s for s in rules["sections"] if s not in ids["ru"]]
    out.add(not missing, "все проекции на месте", "нет: " + ", ".join(missing) if missing else ", ".join(rules["sections"]))
    out.add(ids["ru"] == ids["en"], "разделы RU и EN совпадают", f"{len(ids['ru'])}")

    # реестр чисел
    charts = read_json(QROOT / q / "charts.json")["charts"]
    in_charts = {c for spec in charts.values() for c in chart_ids(spec)}
    ind = [i for i in read_json(QROOT / "indicators.json")["indicators"] if q in i["values"]]
    in_ind = {i["values"][q]["claim"] for i in ind if i["values"][q].get("claim")}
    unknown = sorted(({c for lang in used for _, c in used[lang]} | in_charts | in_ind) - set(claims))
    out.add(not unknown, "каждая ссылка на число есть в реестре", ", ".join(unknown[:8]))
    aloud = set()  # числа, которые звучат в речи и стоят в постах, тоже держатся на реестре
    for name in ("voice.ru.md", "posts.md"):
        if (QROOT / q / name).exists():
            aloud |= quarterly_voice.claim_ids((QROOT / q / name).read_text(encoding="utf-8"))
    idle = sorted(set(claims) - {c for _, c in used["ru"]} - in_charts - in_ind - aloud)
    out.add(not idle, "в реестре нет лишних записей", ", ".join(idle[:8]))
    out.add({c for _, c in used["ru"]} == {c for _, c in used["en"]}, "в RU и EN одни и те же числа",
            ", ".join(sorted({c for _, c in used["ru"]} ^ {c for _, c in used["en"]})[:8]))
    wrong = []
    for lang in used:
        for text, c in used[lang]:
            if c in claims and digits(text) and digits(text) not in digits(claims[c]["show_" + lang]) \
                    and digits(claims[c]["show_" + lang]) not in digits(text):
                wrong.append(f"{lang}:{c} «{text}» ≠ «{claims[c]['show_' + lang]}»")
    for i in ind:
        v = i["values"][q]
        c = claims.get(v.get("claim"), {})
        wrong += [f"показатель {i['id']}: «{v[k]}» ≠ «{c[k]}»" for k in ("show_ru", "show_en") if c and digits(v[k]) not in digits(c[k])]
    out.add(not wrong, "число в тексте и на панели равно числу в реестре", "; ".join(wrong[:5]))
    fields = ("show_ru", "show_en", "what_ru", "what_en", "who_ru", "who_en", "date", "url", "quote", "grade", "checked")
    holes = [f"{c}.{f}" for c, x in claims.items() for f in fields if not x.get(f)]
    out.add(not holes, "у каждого числа есть источник, цитата, дата, вид доказательства", ", ".join(holes[:6]))
    series_path = QROOT / q / "series.json"
    calc = [c for c, x in claims.items() if x.get("calc")]
    bad_calc = wrong_calcs(claims, read_json(series_path)["series"] if series_path.exists() else {})
    out.add(not bad_calc, "расчётные числа сходятся с правилом расчёта", "; ".join(bad_calc[:4]) or f"{len(calc)}")
    loose = {lang: unlinked_numbers(fronts[lang]["sub"] + "\n" + bodies[lang], rules["free_numbers"]) for lang in bodies}
    out.add(not loose["ru"] and not loose["en"], "нет чисел без источника", " | ".join((loose["ru"] + loose["en"])[:6]))
    free, typed = rules["free_numbers"] + rules["free_chart_numbers"], []
    for name, spec in charts.items():
        known = named_numbers(chart_ids(spec), claims)
        typed += [f"{name}: {x}" for text in captions(spec) for x in unlinked_numbers(text, free, known)] + [f"{name}: {x}" for x in wrong_units(spec, claims)]
    known = named_numbers({c for _, c in used["ru"]}, claims)
    typed += [f"шапка {lang}: {x}" for lang in fronts for k in ("title", "accent", "headline", "description", "teaser", "cover_alt", "made")
              for x in unlinked_numbers(fronts[lang].get(k, ""), free, known)]
    out.add(not typed, "в подписях графиков и в шапке нет чисел без источника", " | ".join(typed[:6]))

    # качество источников
    start, end = quarter_range(q)
    body_claims = {c for _, c in used["ru"] if c in claims}
    fresh = sum(claims[c]["date"] >= start.isoformat() for c in body_claims)
    share = lambda part: round(100 * part / max(1, len(body_claims)))
    out.add(share(fresh) >= lim["fresh_share"], f"чисел, опубликованных в квартале, ≥{lim['fresh_share']}%",
            f"{share(fresh)}% ({fresh} из {len(body_claims)})")
    docs = sum(claims[c]["grade"] == "doc" for c in body_claims)
    out.add(share(docs) >= lim["doc_share"], f"чисел из документов ≥{lim['doc_share']}%", f"{share(docs)}%")
    own = [u for _, u in LINK.findall(ru) if u.startswith("n:")]
    news_linked = {int(u[2:]) for u in own} | {claims[c]["news"] for c in body_claims if claims[c].get("news")}
    out.add(len(news_linked) >= lim["news_links"], f"ссылок на новости «Датаиста» ≥{lim['news_links']}", f"{len(news_linked)}")
    urls = {s["url"] for c in body_claims for s in sources_of(claims[c])}
    ext = {domain(u) for u in urls}
    out.add(len(urls) >= lim["primary_links"], f"внешних источников ≥{lim['primary_links']}", f"{len(urls)} адресов, {len(ext)} сайтов")
    known = {n for n, _ in news_numbers().values()}
    lost = sorted(news_linked - known)
    out.add(not lost, "все новости по номерам существуют", ", ".join(map(str, lost[:8])))

    # показатели и прогнозы
    out.add(len(ind) >= lim["indicators"], f"показателей для сравнения по кварталам ≥{lim['indicators']}", f"{len(ind)}")
    with_prev = [i for i in ind if len(i["values"]) > 1]
    out.add(len(with_prev) >= lim["indicators_with_previous"], f"с прошлым значением ≥{lim['indicators_with_previous']}", f"{len(with_prev)}")
    fc = read_json(QROOT / q / "forecasts.json")["forecasts"]
    full = [f for f in fc if all(f.get(k) for k in ("ru", "en", "by", "p", "rule_ru", "rule_en", "url"))]
    out.add(len(full) >= lim["forecasts"] and len(full) == len(fc),
            f"прогнозов с датой, вероятностью и правилом проверки ≥{lim['forecasts']}", f"{len(full)}")

    # замер повестки
    pulse = read_json(QROOT / q / "pulse.json")
    out.add(make_pulse(q) == pulse, "pulse.json воспроизводится одной командой", f"{pulse['total']['items']} новостей")
    acc = pulse["accuracy"]
    out.add(acc["accept"] >= lim["accuracy"], f"тема новости подходит по смыслу ≥{lim['accuracy']}% на контрольной выборке", f"{acc['accept']}%, {acc['sample']}")

    # стиль
    text = visible_text(ru)
    hits = [f"{name}: «{m.group(0)}»" for name, pat in rules["style_ru"].items() for m in re.finditer(pat, text, re.I)]
    out.add(not hits, "правила редактора", "; ".join(hits[:8]))
    hits = [f"{name}: “{m.group(0)}”" for name, pat in rules["style_en"].items()
            for m in re.finditer(pat, visible_text(bodies["en"]), re.I)]
    out.add(not hits, "стиль английской версии", "; ".join(hits[:8]))

    # читатель и слушатель
    easy = {lang: reading(fronts[lang], bodies[lang]) for lang in bodies}
    for keys, what in ((("paragraph_chars", "paragraph_numbers"), "абзацы: до {} знаков и до {} чисел"),
                       (("sentence_words", "sentence_words_mean"), "предложения: до {} слов, в среднем до {}"),
                       (("dashes_per_1000", "bold_leads_share"), "тире до {} на тысячу знаков, абзацев с жирным началом до {}%"),
                       (("deck_chars",), "подводка до {} знаков")):
        most = [rules["reader"][k] for k in keys]
        out.add(all(easy[lang][k] <= m for lang in easy for k, m in zip(keys, most)), what.format(*most),
                "; ".join(f"{lang.upper()} {' и '.join(str(easy[lang][k]) for k in keys)}" for lang in easy))
    quarterly_voice.check(q, rules, claims, out)
    import quarterly_page
    import quarterly_posts
    quarterly_posts.check(q, rules, claims, {lang: quarterly_page.page_url(q, lang) for lang in ("ru", "en")}, out)

    # графики: их считает сама вёрстка, страница собирается в памяти
    want, pages = rules["page"], {lang: quarterly_page.Page(q, lang) for lang in ("ru", "en")}
    for p in pages.values():
        p.render()
    forms = pages["ru"].forms
    kinds = collections.Counter(forms)
    out.add(len(forms) >= want["charts"] and len(kinds) >= want["chart_forms"] and max(kinds.values()) <= want["same_form"],
            f"графиков ≥{want['charts']}, разных видов ≥{want['chart_forms']}, одного вида до {want['same_form']}", f"{len(forms)} и {len(kinds)}")
    out.add(forms == pages["en"].forms, "графики RU и EN одни и те же")
    silent = [k for k, x in charts.items() if k not in ("cover", "pulse") and not x.get("source")
              and '"claim' not in json.dumps(x) and "](c:" not in json.dumps(x)]
    out.add(not silent, "у каждого графика подписан источник", ", ".join(silent))

    if args.online:
        check_sources(claims, out)
    return out.show()


def calc_value(rule: str, series: dict) -> float | None:
    """Значение расчётного числа. Правило: series:ряд/ключ/ключ, sum:a+b, ratio:a+b/c+d (проценты) или quot:a/b."""
    kind, _, arg = rule.partition(":")
    if kind == "series":
        node = series
        for key in arg.split("/"):
            node = node.get(key) if isinstance(node, dict) else None
        return node
    if kind == "sum":  # вычитание — слагаемое со знаком минус: sum:100+-96
        return sum(float(x) for x in arg.split("+"))
    if kind in ("ratio", "quot"):  # числитель/знаменатель, в каждом — числа через «+»; ratio даёт проценты
        a, b = (sum(float(x) for x in part.split("+")) for part in arg.split("/"))
        return (100 if kind == "ratio" else 1) * a / b
    return None


def worked_out(rule: str, claims: dict, series: dict):
    """Число для подписи графика по правилу из fill: записи реестра, числа и series:путь, между ними + - * / через пробел, слева направо."""
    def one(token: str):
        value = calc_value(token, series) if token.startswith("series:") else claims[token]["value"] if token in claims else float(token) if token[0].isdigit() else None
        return value if value is not None else sys.exit(f"charts.json: в правиле «{rule}» нет такого числа — {token}")
    first, *rest = rule.split()
    value = one(first)
    for sign, token in zip(rest[::2], rest[1::2]):
        value = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}[sign](value, one(token))
    return value


def wrong_calcs(claims: dict, series: dict) -> list[str]:
    """Расчётные числа, которые не сошлись с правилом. Точность — столько знаков, сколько записано в value."""
    out = []
    for cid, x in claims.items():
        if x.get("calc"):
            got = calc_value(x["calc"], series)
            digits_after = len(str(x["value"]).partition(".")[2]) if isinstance(x["value"], float) else 0
            if got is None or abs(got - x["value"]) > 0.5000001 * 10 ** -digits_after:
                out.append(f"{cid}: в реестре {x['value']}, по правилу {got}")
    return out


# ── сверка с источниками ─────────────────────────────────────────────────────

class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts, self.depth = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        else:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1
        else:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)


def page_text(source: str) -> str:
    parser = _Text()
    parser.feed(source)
    return "".join(parser.parts)


def fetch_text(url: str) -> tuple[str, str]:
    """(код ответа, текст страницы). PDF читается через pdftotext, xlsx и архивы с csv — как строки подряд."""
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "page"
        r = subprocess.run(["curl", "-sSL", "--compressed", "-m", "60", "-A", "Mozilla/5.0 (compatible; link-check/1.0)",
                            "-H", "Accept-Language: en", "-o", str(raw), "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip() or "нет ответа"
        if not raw.exists():
            return code, ""
        data = raw.read_bytes()
        if data[:4] == b"%PDF":
            subprocess.run(["pdftotext", "-layout", str(raw), str(raw) + ".txt"], check=False, capture_output=True)
            p = Path(str(raw) + ".txt")
            return code, p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        if data[:2] == b"PK" and zipfile.is_zipfile(raw):
            with zipfile.ZipFile(raw) as z:
                data = b" ".join(z.read(n) for n in z.namelist()
                                 if re.match(r"xl/(sharedStrings|worksheets/)|.*\.(csv|txt|md)$", n))
        source = data.decode("utf-8", "ignore")
        # часть сайтов отдаёт текст только внутри JSON — ищем цитату и там
        return code, page_text(source) + " " + source.replace("\\u0026", "&")


def squash(s: str) -> str:
    s = html.unescape(s).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    s = re.sub(r"</?[a-z][^<>]*>", " ", s)  # только теги: в статьях бывает «p < 0,01»
    return re.sub(r"[^a-zа-яё0-9%$€£.]+", "", s)


def sources_of(x: dict) -> list[dict]:
    """Страницы, на которых держится число: основная и дополнительные из поля more."""
    return [x, *x.get("more", [])]


def live_value(rule: dict, text: str) -> float | None:
    """Живой счётчик: числа на странице растут каждый день, поэтому сверяем не цитату, а заново посчитанную долю в процентах.
    num и den — выражения с одной группой, складываются все разные совпадения."""
    total = lambda rx: sum(float(v.replace(",", "")) for v in dict.fromkeys(re.findall(rx, text)))
    bottom = total(rule["den"])
    return 100 * total(rule["num"]) / bottom if bottom else None


def check_sources(claims: dict, out: Report) -> None:
    page = lambda s: s.get("open_url") or s["url"]
    urls = sorted({page(s) for x in claims.values() for s in sources_of(x)})
    with ThreadPoolExecutor(8) as pool:
        pages = dict(zip(urls, pool.map(fetch_text, urls)))
    flat = {u: squash(text) for u, (_, text) in pages.items()}
    dead, missing, live, found, total = [], [], [], 0, 0
    for cid, x in claims.items():
        for s in sources_of(x):
            total += 1
            parts = [squash(p) for p in re.split(r"\s*(?:…|\.\.\.|\[…\])\s*", s["quote"]) if len(squash(p)) > 3]
            if s.get("live") and pages[page(s)][0].startswith("2"):
                got = live_value(s["live"], pages[page(s)][1])
                if got is not None and round(got) == round(x["value"]):
                    found += 1
                    live.append(f"{cid} {got:.1f}% (в реестре {x['value']}%)")
                else:
                    missing.append(f"{cid}: сейчас {got}, в реестре {x['value']}")
            elif parts and all(p in flat[page(s)] for p in parts):
                found += 1
            elif not pages[page(s)][0].startswith("2"):
                dead.append(f"{cid} ({pages[page(s)][0]})")
            else:
                missing.append(cid)
    print(f"Цитата найдена на странице источника: {found} из {total}")
    if live:
        print("  живые счётчики, пересчитаны по странице:", ", ".join(live))
    if dead:
        print("  сайт не отдал страницу скрипту:", ", ".join(dead))
    if missing:
        print("  страница открылась, цитаты в тексте нет (проверить глазами):", ", ".join(missing))
    print()
    out.add(not missing, "цитаты есть на страницах источников", ", ".join(missing[:8]))


# ── сборка и следующий выпуск ────────────────────────────────────────────────

def cmd_build(args) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import quarterly_page
    return quarterly_page.build(args.quarter, args.apply)


def cmd_preview(args) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import quarterly_page
    return quarterly_page.preview(args.quarter, Path(args.out))


def skeleton(path: Path, title: str, keep: tuple[str, ...] = ()) -> str:
    """Разделы прошлого файла без текста. Разделы из keep переносятся целиком: их каждый квартал заново не пишут."""
    head, *parts = re.split(r"^(?=## )", path.read_text(encoding="utf-8"), flags=re.M)
    out = [re.sub(r"^# .*", title, head).strip()]
    for part in parts:
        heading, name = part.split("\n", 1)[0], (re.search(r"\{#([\w-]+)\}", part) or [None, ""])[1]
        if name in keep:
            out.append(part.strip())
        elif name.startswith("reel"):
            out += [f"## {name[4:]}. Название {{#{name}}}"] + re.findall(r"^### .*", part, re.M)
        else:
            out.append(heading)
    return "\n\n".join(out) + "\n"


def cmd_new(args) -> int:
    q, prev = args.quarter, shift_quarter(args.quarter, -1)
    quarter_range(q)
    src, dst = QROOT / prev, QROOT / q
    if not src.exists():
        sys.exit(f"Нет предыдущего выпуска {prev}: разделы и прогнозы брать неоткуда")
    if dst.exists():
        sys.exit(f"Папка {dst.relative_to(ROOT)} уже есть")
    files = {}
    for lang in ("ru", "en"):
        front, body = load_report(prev, lang)
        head = "\n".join(f"{k}: " for k in front)
        files[f"report.{lang}.md"] = f"---\n{head}\n---\n\n" + "\n\n".join(re.findall(r"^## .*$", body, re.M)) + "\n"
    files["claims.json"] = json.dumps({"claims": {}}, ensure_ascii=False, indent=1) + "\n"
    charts = read_json(src / "charts.json")  # графики те же: сравнивать кварталы можно, только если id чисел не меняются
    charts["charts"].get("pulse", {}).pop("marks", None)
    files["charts.json"] = json.dumps(charts, ensure_ascii=False, indent=1) + "\n"
    files["forecasts.json"] = json.dumps({"forecasts": []}, ensure_ascii=False, indent=1) + "\n"
    files["voice.ru.md"] = skeleton(src / "voice.ru.md", f"# Речь, {q}", keep=("say",))
    files["posts.md"] = skeleton(src / "posts.md", f"# Посты, {q}")
    print(f"Новая папка {dst.relative_to(ROOT)}: {', '.join(files)}\n")
    print("Графики перенесены из прошлого выпуска: обновите подписи и заведите в claims.json числа с теми же id.\n")
    print("Обновить показатели (quarterly/indicators.json):")
    for i in read_json(QROOT / "indicators.json")["indicators"]:
        last = max(i["values"])
        print(f"  {i['id']:<12} {i['cadence_ru']:<20} последнее {last}: {i['values'][last]['show_ru']:<14} {i['url']}")
    print(f"\nПроверить прогнозы выпуска {prev}:")
    for f in read_json(src / "forecasts.json")["forecasts"]:
        print(f"  до {f['by']}  p={f['p']}  {f['ru']}\n      правило: {f['rule_ru']}  {f['url']}")
    if args.apply:
        dst.mkdir()
        for name, text in files.items():
            (dst / name).write_text(text, encoding="utf-8")
        print(f"\nЗаписано. Дальше: python3 scripts/quarterly.py pulse {q} --apply")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Квартальный отчёт «Датаиста»")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, has_q in (("pulse", cmd_pulse, True), ("series", cmd_series, True), ("accuracy", cmd_accuracy, False),
                            ("gaps", cmd_gaps, True), ("check", cmd_check, True), ("build", cmd_build, True), ("preview", cmd_preview, True), ("new", cmd_new, True)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        if has_q:
            p.add_argument("quarter", help="например, 2026Q4")
        if name in ("pulse", "series", "build", "new"):
            p.add_argument("--apply", action="store_true", help="записать результат")
        if name == "preview":
            p.add_argument("out", help="папка, куда положить страницы")
        if name == "gaps":
            p.add_argument("--least", type=int, default=5, help="со скольких заголовков показывать имя")
        if name == "check":
            p.add_argument("--online", action="store_true", help="открыть источники и найти в них цитаты")
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
