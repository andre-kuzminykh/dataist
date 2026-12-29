"""Сборка страниц квартального отчёта: Markdown + реестр чисел → HTML.

Вызывается из scripts/quarterly.py build. Вёрстка — quarterly/template.html, здесь только
перевод содержимого в разметку. Внешних библиотек нет: графики — HTML и встроенный SVG,
цвета берут из переменных страницы, поэтому сами меняются в тёмной теме.

Шапка отчёта: kicker — строка над заголовком, headline — заголовок страницы, title и accent —
заголовок для поиска и карточек, sub — подводка (ссылки в ней работают), made — кто собирал.

Разметка текста (подмножество Markdown):
  ## Тема. Вывод {#якорь}        раздел; тема идёт в оглавление, вывод стоит под ней крупно
  [57,8%](c:ramp)                число из claims.json: ссылка на источник и карточка с цитатой
  [слова](n:11036)               новость «Датаиста» по короткому номеру
  [слова](https://…)             внешняя ссылка
  ::: summary                    крупные абзацы под первым экраном, до строки :::
  ::: note Заголовок             совет в конце раздела
  ::: dates                      строки «1 октября | событие»
  ::: table Заголовок            таблица через |, на телефоне каждая строка отдельно
  ::: chart имя                  график из charts.json: bars, steps или line
  ::: panel|pulse|calc|forecasts|sources   готовые блоки
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

import quarterly as Q
import quarterly_voice

NB = "\u00a0"
WJ = "\u2060"  # невидимый знак, который не даёт разорвать строку после дефиса
SITE = Q.SITE

STR = {
    "ru": {
        "lang": "ru", "dir": "technology", "site": "Датаист / Технологии", "brand": "ДАТАИСТ",
        "toc": "Оглавление", "close": "Закрыть", "home": "На главную", "theme": "Сменить тему", "langs": "Язык",
        "open_source": "Открыть источник", "open_news": "Новость на «Датаисте»", "q": ["«", "»"],
        "grade": {"doc": "документ", "measure": "замер", "claim": "заявление"},
        "how": "Нажмите на подчёркнутое число, и откроется источник. Точками подчёркнуто то, что компания говорит о себе сама или что известно с чужих слов.",
        "reading": "{n} минут чтения", "listen": "Слушать отчёт", "of100": "{} из ста",
        "table": "Те же данные таблицей", "value": "Значение", "what": "Что измерено", "who": "Кто и когда",
        "panel": "Показатель", "q_name": "{n}-й квартал",
        "sources_head": ("Все числа отчёта: ", "{n} записей", "{u} источников"), "download": "Скачать реестр чисел (CSV)",
        "latest": "Ещё о технологиях", "items": "новостей",
        "months": ["", "января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября",
                   "октября", "ноября", "декабря"],
        "mon": ["", "янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"],
        "sub_p": "Следующий выпуск выйдет в конце марта. О новых материалах пишу в Telegram.", "sub_b": "Открыть Telegram",
        "cats": [("all", "Все"), ("learning", "Обучение"), ("research", "Исследования"), ("tech", "Технологии"),
                 ("cases", "Кейсы"), ("thoughts", "Мысли"), ("news", "Новости")],
        "calc": {
            "h": "Посчитайте свой порог", "hand": "Сделать самому", "check": "Проверить за ИИ", "accept": "Проходит без переделки",
            "min": "мин",
            "win": "С ИИ на задачу уйдёт {a} мин вместо {h}, экономия {p}%.", "lose": "С ИИ на задачу уйдёт {a} мин вместо {h}, потеря {p}%.",
            "zero": "С ИИ на задачу уйдут те же {h} мин.", "thr": "Начинать с него выгодно, когда без переделки проходит больше {t}% работ.",
            "never": "Проверка занимает не меньше, чем сама работа, поэтому он здесь не окупится.",
            "note": "Время — это проверка и переделка того, что не прошло. Формула и начальные числа взяты из работы OpenAI о GDPval, 39% — доля GPT-5. Время генерации и цена пропущенной ошибки не учтены."},
    },
    "en": {
        "lang": "en", "dir": "technology/en", "site": "Dataist / Technology", "brand": "DATAIST",
        "toc": "Contents", "close": "Close", "home": "Home", "theme": "Switch theme", "langs": "Language",
        "open_source": "Open the source", "open_news": "Story on Dataist", "q": ["“", "”"],
        "grade": {"doc": "document", "measure": "measurement", "claim": "claim"},
        "how": "Select an underlined number to open its source. A dotted line marks what a company says about itself or what is known second-hand.",
        "reading": "{n} min read", "listen": "Listen to the report", "of100": "{} out of 100",
        "table": "The same data as a table", "value": "Value", "what": "What was measured", "who": "Who and when",
        "panel": "Indicator", "q_name": "Q{n}",
        "sources_head": ("Every number in the report: ", "{n} entries", "{u} sources"), "download": "Download the numbers (CSV)",
        "latest": "More on technology", "items": "stories",
        "months": ["", "January", "February", "March", "April", "May", "June", "July", "August", "September",
                   "October", "November", "December"],
        "mon": ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "sub_p": "The next issue comes out at the end of March. New pieces are announced on Telegram, in Russian.", "sub_b": "Open Telegram",
        "cats": [("all", "All"), ("learning", "Learning"), ("research", "Research"), ("tech", "Technology"),
                 ("cases", "Cases"), ("thoughts", "Thoughts"), ("news", "News")],
        "calc": {
            "h": "Work out your own threshold", "hand": "Do it yourself", "check": "Check the AI’s result", "accept": "Accepted without rework",
            "min": "min",
            "win": "With AI the task takes {a} min instead of {h}, a saving of {p}%.", "lose": "With AI the task takes {a} min instead of {h}, a loss of {p}%.",
            "zero": "With AI the task takes the same {h} min.", "thr": "It pays to start with AI when more than {t}% of results need no rework.",
            "never": "Checking takes at least as long as the work itself, so AI will not pay off here.",
            "note": "The time is checking plus redoing what was not accepted. The formula and starting values come from OpenAI’s GDPval paper; 39% is GPT-5’s share. Generation time and the cost of a missed error are left out."},
    },
}


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def attr(s: str) -> str:
    return html.escape(re.sub(r"\s+", " ", s), quote=True)


def typo(s: str, lang: str) -> str:
    """Неразрывные пробелы: тире, предлоги, число с единицей."""
    s = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", NB, s)
    if lang == "ru":
        s = re.sub(r" (?=[—–] )", NB, s)
        s = re.sub(r"(?<![\w-])((?:[аиоукся]|в|во|ко|со|об|на|не|ни|но|за|из|от|до|по|для|или|при|над|под|без|про|из-за)) (?=\S|$)",
                   r"\1" + NB, s, flags=re.I)
        s = re.sub(r"(?<=[А-Яа-яЁё]) (?=(?:ли|бы|же)(?!\w))", NB, s)
        s = re.sub(r"(?<!\w)(из|нью)-(?=(?:за|под|йорк))", r"\1-" + WJ, s, flags=re.I)
        s = re.sub(r"(?<=\w)-(?=(?:то|либо|нибудь)(?!\w))", "-" + WJ, s)
        s = re.sub(r"(?<=\d) (?=(?:млрд|млн|трлн|ГВт|МВт|ТВт|ГБ|лет|из|ма[йя])\b"
                   r"|тыс|миллион|миллиард|мин|час|дн|мес|недел|квартал|год|раз|январ|феврал|март|апрел|июн|июл|август|сентябр|октябр|ноябр|декабр)", NB, s)
    else:
        s = re.sub(r"(?<=\d) (?=(?:billion|million|trillion|thousand|GW|MW|TWh|GB|hours|minutes|months|days|years|of)\b)", NB, s)
        s = re.sub(r"\b(January|February|March|April|May|June|July|August|September|October|November|December) (?=\d)", r"\1" + NB, s)
        s = re.sub(r" (?=[—–] )", NB, s)
    s = re.sub(r"(?<=\d)–(?=\d)", WJ + "–" + WJ, s)  # «22–25 лет» не рвётся
    return re.sub(r"(?<![\w-])([A-ZА-ЯЁ]{1,4}-)(?=\w)", r"\1" + WJ, s)  # «ИИ-ответ», «GPT-6» тоже


def fdate(iso: str, lang: str, short: bool = False) -> str:
    d = dt.date.fromisoformat(iso)
    s = STR[lang]
    if short:
        return f"{d.day}{NB}{s['mon'][d.month]}" if lang == "ru" else f"{s['mon'][d.month]}{NB}{d.day}"
    return f"{d.day}{NB}{s['months'][d.month]} {d.year}" if lang == "ru" else f"{s['months'][d.month]}{NB}{d.day}, {d.year}"


class Page:
    def __init__(self, q: str, lang: str) -> None:
        self.q, self.lang, self.s = q, lang, STR[lang]
        base = Q.QROOT / q
        self.front, self.body = Q.load_report(q, lang)
        self.claims = Q.read_json(base / "claims.json")["claims"]
        self.charts = Q.read_json(base / "charts.json")["charts"]
        self.forecasts = Q.read_json(base / "forecasts.json")["forecasts"]
        self.indicators = [i for i in Q.read_json(Q.QROOT / "indicators.json")["indicators"] if q in i["values"]]
        self.pulse = Q.read_json(base / "pulse.json")
        self.themes = Q.Themes()
        self.used: list[str] = []
        self.toc: list[tuple[str, str]] = []

    # ── строки ───────────────────────────────────────────────────────────────

    def t(self, obj: dict, key: str) -> str:
        return obj.get(f"{key}_{self.lang}") or obj.get(self.lang if key == "" else key) or ""

    def claim_link(self, text: str, cid: str, cls: str = "") -> str:
        c = self.claims[cid]
        if cid not in self.used:
            self.used.append(cid)
        title = f"{self.t(c, 'who')} · {self.s['grade'][c['grade']]}"
        if len(text) <= 20 and re.search(r"\d", text):  # «67 миллионов» не рвётся на две строки
            text = text.replace(" ", NB)
        return (f'<a class="c c-{c["grade"]}{cls}" data-c="{cid}" href="{attr(c["url"])}" target="_blank" '
                f'rel="noopener" title="{attr(title)}">{esc(typo(text, self.lang))}</a>')

    def inline(self, s: str) -> str:
        out, pos = [], 0
        for m in re.finditer(r"\[([^\]\[]+)\]\(([^)\s]+)\)|\*\*(.+?)\*\*|`([^`]+)`", s):
            out.append(esc(typo(s[pos:m.start()], self.lang)))
            if m.group(3) is not None:
                out.append(f"<b>{self.inline(m.group(3))}</b>")
            elif m.group(4) is not None:
                out.append(f"<code>{esc(m.group(4))}</code>")
            else:
                text, url = m.group(1), m.group(2)
                if url.startswith("c:"):
                    out.append(self.claim_link(text, url[2:]))
                else:
                    if url.startswith("n:"):
                        url = f"{SITE}/{url[2:]}"
                    out.append(f'<a class="src" href="{attr(url)}" target="_blank" rel="noopener">{esc(typo(text, self.lang))}</a>')
            pos = m.end()
        out.append(esc(typo(s[pos:], self.lang)))
        return "".join(out)

    # ── блоки текста ─────────────────────────────────────────────────────────

    def blocks(self, src: str) -> str:
        lines, i, out, open_section = src.split("\n"), 0, [], False
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            if line.startswith(":::"):
                name, _, rest = line[3:].strip().partition(" ")
                j = i + 1
                while j < len(lines) and lines[j].strip() != ":::":
                    j += 1
                out.append(self.block(name, rest.strip(), "\n".join(lines[i + 1:j])))
                i = j + 1
                continue
            m = re.match(r"(#{2,3})\s+(.*?)(?:\s*\{#([\w-]+)\})?$", line)
            if m:
                if len(m.group(1)) == 2:
                    if open_section:
                        out.append("</section>")
                    topic, _, finding = m.group(2).partition(". ")
                    anchor = m.group(3) or f"s{len(self.toc) + 1}"
                    self.toc.append((anchor, self.inline(topic)))
                    title = f"<span>{self.inline(topic)}</span> {self.inline(finding)}" if finding else self.inline(topic)
                    out.append(f'<section class="wrap anchor" id="{anchor}">\n<h2 class="h2">{title}</h2>')
                    open_section = True
                else:
                    out.append(f'<h3 class="h3">{self.inline(m.group(2))}</h3>')
                i += 1
                continue
            if re.match(r"[-*]\s+|\d+\.\s+", line):
                tag = "ol" if line[0].isdigit() else "ul"
                items = []
                while i < len(lines) and re.match(r"[-*]\s+|\d+\.\s+", lines[i]):
                    items.append(re.sub(r"^(?:[-*]|\d+\.)\s+", "", lines[i]))
                    i += 1
                out.append(f'<{tag} class="p">' + "".join(f"<li>{self.inline(x)}</li>" for x in items) + f"</{tag}>")
                continue
            para = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r":::|#{2,3}\s|[-*]\s|\d+\.\s", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(f'<p class="p">{self.inline(" ".join(para))}</p>')
        if open_section:
            out.append("</section>")
        return "\n".join(out)

    def block(self, name: str, arg: str, body: str) -> str:
        if name == "summary":
            made = f" {self.front['made']}" if self.front.get("made") else ""
            return (f'<div class="wrap lead">{self.paras(body)}'
                    f'<div class="how">{esc(typo(self.s["how"] + made, self.lang))}</div></div>')
        if name == "note":
            lead = f"<b>{self.inline(arg)}.</b> " if arg else ""
            return self.paras(body, lead).replace("<p>", '<p class="note">')
        if name == "dates":
            rows = [r.split("|", 1) for r in body.strip().split("\n")]
            return '<ul class="rows">' + "".join(
                f'<li><span class="d">{self.inline(d.strip())}</span><span>{self.inline(t.strip())}</span></li>' for d, t in rows) + "</ul>"
        if name == "table":
            return self.table(arg, body)
        if name == "chart":
            return self.chart(arg)
        return getattr(self, "b_" + name)()

    def paras(self, body: str, lead: str = "") -> str:
        parts = [" ".join(p.split()) for p in re.split(r"\n\s*\n", body) if p.strip()]
        return "".join(f"<p>{lead if k == 0 else ''}{self.inline(p)}</p>" for k, p in enumerate(parts))

    def table(self, caption: str, body: str) -> str:
        rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in body.strip().split("\n")]
        rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]
        head, data = rows[0], rows[1:]
        h = "".join(f"<th scope='col'>{self.inline(c)}</th>" for c in head)
        b = ""
        for r in data:
            b += "<tr>" + "".join(
                (f'<th scope="row">{self.inline(c)}</th>' if k == 0 else
                 f'<td data-l="{attr(re.sub("<[^>]+>", "", self.inline(head[k])))}">{self.inline(c)}</td>')
                for k, c in enumerate(r)) + "</tr>"
        cap = f'<div class="fig-h">{self.inline(caption)}</div>' if caption else ""
        return f'<div class="fig">{cap}<table class="tb cards"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

    # ── графики ──────────────────────────────────────────────────────────────

    def figure(self, spec: dict, inner: str, rows: list[tuple[str, str, str]] | None = None) -> str:
        """График: заголовок, рисунок, пояснение. Таблица с теми же данными нужна линиям: у полос и точек все числа подписаны."""
        sub, note = self.t(spec, "sub"), self.t(spec, "note")
        trs = "".join(f"<tr><th scope='row'>{esc(a)}</th><td>{b}</td><td>{esc(c)}</td></tr>" for a, b, c in rows or [])
        table = (f'<details><summary>{self.s["table"]}</summary><div class="tw"><table class="tb plain"><thead><tr>'
                 f'<th>{self.s["what"]}</th><th>{self.s["value"]}</th><th>{self.s["who"]}</th></tr></thead>'
                 f'<tbody>{trs}</tbody></table></div></details>') if rows else ""
        return (f'<figure class="fig"><figcaption><div class="fig-h">{self.inline(self.t(spec, "title"))}</div>'
                + (f'<div class="fig-s">{self.inline(sub)}</div>' if sub else "") + f"</figcaption>{inner}"
                + (f'<div class="fig-c">{self.inline(note)}</div>' if note else "") + table + "</figure>")

    def chart(self, name: str) -> str:
        spec = self.charts[name]
        return getattr(self, "g_" + spec["type"])(spec)

    def row_claim(self, r: dict, key: str = "claim") -> dict:
        return self.claims[r[key]]

    def g_bars(self, spec: dict) -> str:
        """Полосы от общего нуля: подпись, полоса, значение на конце."""
        top = spec.get("max") or max(self.row_claim(r)["value"] for r in spec["rows"])
        out = []
        for r in spec["rows"]:
            c = self.row_claim(r)
            w = max(0.4, 100 * c["value"] / top)
            label, sub = self.t(r, ""), self.t(r, "sub")
            tip = f"{self.t(c, 'show')} · {self.t(c, 'what')}. {self.t(c, 'who')}"
            out.append(
                f'<div class="br{" em" if r.get("em") else ""}" tabindex="0" data-tip="{attr(tip)}">'
                f'<div class="br-l">{self.inline(label)}' + (f"<small>{self.inline(sub)}</small>" if sub else "") + "</div>"
                f'<div class="br-t"><i style="width:{w:.2f}%"></i></div>'
                f'<div class="br-v">{self.claim_link(self.t(c, "show"), r["claim"])}</div></div>')
        two = ' class="two"' if any(r.get("em") for r in spec["rows"]) else ""  # выделенная строка цветная, остальные серые
        return self.figure(spec, f'<div{two}>{"".join(out)}</div>')

    def g_steps(self, spec: dict) -> str:
        """Было → стало на общей шкале: две точки и линия между ними."""
        vals = [self.row_claim(r, k)["value"] for r in spec["rows"] for k in ("claim_from", "claim_to")]
        top = spec.get("max") or max(vals)
        out = []
        for r in spec["rows"]:
            a, b = self.row_claim(r, "claim_from"), self.row_claim(r, "claim_to")
            xa, xb = 100 * a["value"] / top, 100 * b["value"] / top
            lo, hi = min(xa, xb), max(xa, xb)
            label = self.t(r, "")
            tip = f"{label}: {self.t(a, 'show')} → {self.t(b, 'show')}. {self.t(b, 'who')}"
            out.append(
                f'<div class="st" tabindex="0" data-tip="{attr(tip)}"><div class="st-l">{self.inline(label)}'
                + (f"<small>{self.inline(self.t(r, 'sub'))}</small>" if self.t(r, "sub") else "") + "</div>"
                f'<div class="st-t"><i style="left:{lo:.2f}%;width:{hi - lo:.2f}%"></i>'
                f'<b class="a" style="left:{xa:.2f}%"></b><b class="b" style="left:{xb:.2f}%"></b></div>'
                f'<div class="st-v">{self.claim_link(self.t(r, "show_from") or self.t(a, "show"), r["claim_from"], " dim")}'
                f'<span aria-hidden="true">→</span>{self.claim_link(self.t(b, "show"), r["claim_to"])}</div></div>')
        legend = (f'<div class="lgd"><span><i class="a"></i>{self.inline(self.t(spec, "from"))}</span>'
                  f'<span><i class="b"></i>{self.inline(self.t(spec, "to"))}</span></div>')
        return self.figure(spec, legend + "".join(out))

    def g_line(self, spec: dict) -> str:
        """Одна линия во времени; пунктир — порог, пустая точка (aside) в ряд не входит. Два размера: широкий экран и телефон."""
        pts = sorted(((dt.date.fromisoformat(p["x"]), self.claims[p["claim"]], p) for p in spec["points"]), key=lambda x: x[0])
        svg = self._line_svg(spec, pts, 700, 340, "w") + self._line_svg(spec, pts, 340, 300, "n")
        rows = [(f"{fdate(d.isoformat(), self.lang)} · {self.t(p, '')}", self.claim_link(self.t(c, "show"), p["claim"]),
                 self.t(c, "who")) for d, c, p in pts]
        if spec.get("limit", {}).get("claim"):
            lc = self.claims[spec["limit"]["claim"]]
            rows.append((self.t(spec["limit"], ""), self.claim_link(self.t(lc, "show"), spec["limit"]["claim"]), self.t(lc, "who")))
        return self.figure(spec, f'<div class="ln">{svg}</div>', rows)

    def _line_svg(self, spec: dict, pts: list, w: int, h: int, cls: str) -> str:
        narrow = cls == "n"
        ml, mr, mt, mb = 34, 16 if narrow else 74, 22, 30
        x0 = dt.date.fromisoformat(spec["from"]).toordinal()
        x1 = dt.date.fromisoformat(spec["to"]).toordinal()
        top = spec["max"]
        X = lambda d: ml + (w - ml - mr) * (d.toordinal() - x0) / (x1 - x0)
        Y = lambda v: mt + (h - mt - mb) * (1 - v / top)
        unit = spec.get("unit", "")
        o = [f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{attr(re.sub("<[^>]+>", "", self.inline(self.t(spec, "title"))))}">']
        for v in spec["ticks"]:
            o.append(f'<line class="gr" x1="{ml}" x2="{w - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
                     f'<text class="ax" x="{ml - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}{unit}</text>')
        for m in spec.get("labels", []):  # подписи точек словами вместо месяцев
            x = X(dt.date.fromisoformat(m["x"]))
            o.append(f'<line class="tk" x1="{x:.1f}" x2="{x:.1f}" y1="{h - mb}" y2="{h - mb + 5}"/>'
                     f'<text class="ax" x="{x:.1f}" y="{h - mb + 19}" text-anchor="middle">{esc(m[self.lang])}</text>')
        for m in spec.get("months", []):
            d = dt.date.fromisoformat(m + "-01")
            if narrow and m not in spec.get("months_narrow", spec["months"]):
                continue
            lab = f"{self.s['mon'][d.month]} {str(d.year)[2:]}" if d.month in (1, 10) and d.year else self.s["mon"][d.month]
            o.append(f'<line class="tk" x1="{X(d):.1f}" x2="{X(d):.1f}" y1="{h - mb}" y2="{h - mb + 5}"/>'
                     f'<text class="ax" x="{X(d):.1f}" y="{h - mb + 19}" text-anchor="middle">{esc(lab)}</text>')
        if spec.get("limit"):
            limit = spec["limit"]  # порог — число из реестра или просто отметка на шкале
            y = Y(self.claims[limit["claim"]]["value"] if limit.get("claim") else limit["value"])
            o.append(f'<line class="lim" x1="{ml}" x2="{w - mr}" y1="{y:.1f}" y2="{y:.1f}"/>'
                     f'<text class="liml" x="{ml + 4}" y="{y - 8:.1f}">{esc(self.t(limit, "short"))}</text>')
        path = "M" + " L".join(f"{X(d):.1f} {Y(c['value']):.1f}" for d, c, p in pts if not p.get("aside"))
        o.append(f'<path class="ln1" d="{path}"/>')
        last = max(d for d, c, p in pts if not p.get("aside"))
        for d, c, p in pts:
            kind = " off" if p.get("aside") else " last" if d == last else ""
            x, y, tip = X(d), Y(c["value"]), f"{self.t(c, 'show')} · {self.t(p, '')}, {fdate(d.isoformat(), self.lang)}"
            o.append(f'<g class="pt" tabindex="0" data-tip="{attr(tip)}"><circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="14"/>'
                     f'<circle class="dot{kind}" cx="{x:.1f}" cy="{y:.1f}" r="5"/></g>')
            pos = p.get("label_narrow" if narrow else "label", p.get("label"))
            if pos:
                dx, dy, an = {"r": (12, 5, "start"), "l": (-12, 5, "end"), "t": (0, -13, "middle"), "tl": (-8, -11, "end"), "b": (6, 23, "middle"), "bb": (0, 31, "middle")}[pos]
                o.append(f'<text class="lbl" x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{an}">{esc(self.t(p, "name") + ", " if p.get("name_ru") and not narrow else "")}{esc(self.t(c, "show"))}</text>')
        o.append("</svg>")
        return "".join(o)

    # ── готовые блоки ────────────────────────────────────────────────────────

    def b_panel(self) -> str:
        """Показатели таблицей: прошлый квартал и этот. Подпись под числом — если оно за другой срок."""
        rows, small = "", lambda t: f"<small>{esc(typo(t, self.lang))}</small>" if t else ""
        for i in self.indicators:
            now, before = i["values"][self.q], max((k for k in i["values"] if k < self.q), default=None)
            show = self.t(now, "show")
            new = self.claim_link(show, now["claim"], " now") if now.get("claim") else f'<span class="now">{esc(typo(show, self.lang))}</span>'
            was = "—"
            if before:
                b = i["values"][before]
                was = esc(typo(self.t(b, "show"), self.lang)) + small(self.t(b, "label") or ("" if before == Q.shift_quarter(self.q, -1) else self.quarter_name(before)))
            rows += (f'<tr><th scope="row">{self.inline(self.t(i, "name"))}</th><td>{was}</td><td>{new}{small(self.t(now, "label"))}</td></tr>')
        head = "".join(f'<th scope="col">{h}</th>' for h in (self.s["panel"], self.quarter_name(Q.shift_quarter(self.q, -1)), self.quarter_name(self.q)))
        return f'<table class="tb ind"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'

    def quarter_name(self, q: str) -> str:
        """«3-й квартал» для того же года, иначе с годом."""
        name = self.s["q_name"].format(n=q[-1])
        return name if q[:4] == self.q[:4] else f"{name} {q[:4]}"

    def b_pulse(self) -> str:
        spec = self.charts["pulse"]
        months = list(self.pulse["months"])
        head = "".join(f"<th>{self.s['mon'][int(m[5:])]}</th>" for m in months)
        body = ""
        for t in self.themes.meta:
            body += (f'<tr><th scope="row">{esc(t[self.lang])}</th>'
                     + "".join(f"<td>{self.num(self.pulse['months'][m]['share'][t['key']])}%</td>" for m in months) + "</tr>")
        total = f'<tr><th scope="row">{self.s["items"].capitalize()}</th>' + "".join(
            f"<td>{self.num(self.pulse['months'][m]['items'])}</td>" for m in months) + "</tr>"
        rows = "".join(f"<span>{esc(t[self.lang])}</span>" for t in self.themes.meta)
        start, end = Q.quarter_range(self.q)
        fill = {"n": self.num(self.pulse["total"]["items"]), "acc": self.pulse["accuracy"]["accept"]}
        title, note = (self.t(spec, k).format(**fill) for k in ("title", "note"))
        cfg = {"src": "news.json", "days": (end - start).days + 1, "start": start.isoformat(),
               "themes": [t[self.lang] for t in self.themes.meta], "mon": self.s["mon"], "site": SITE,
               "marks": [{"d": (dt.date.fromisoformat(m["date"]) - start).days, "k": self.themes.order.index(m["theme"]),
                          "t": m[self.lang]} for m in spec.get("marks", [])]}
        return (f'<figure class="fig wide" id="pulse"><figcaption><div class="fig-h">{self.inline(ru_plural(title) if self.lang == "ru" else title)}</div>'
                f'<div class="fig-s">{self.inline(self.t(spec, "sub"))}</div></figcaption>'
                f'<div class="pulse" data-pulse="{attr(json.dumps(cfg, ensure_ascii=False))}"><div class="pls">{rows}</div></div>'
                f'<div class="fig-c">{self.inline(note)}</div>'
                f'<details><summary>{self.s["table"]}</summary><div class="tw"><table class="tb plain num">'
                f'<thead><tr><th></th>{head}</tr></thead><tbody>{body}{total}</tbody></table></div></details></figure>')

    def num(self, v) -> str:
        if isinstance(v, int) or float(v).is_integer() and v >= 1000:
            s = f"{int(v):,}"
            return s.replace(",", NB if v >= 10000 else "") if self.lang == "ru" else s  # 2103, но 45 394
        s = f"{v:.1f}"
        return s.replace(".", ",") if self.lang == "ru" else s

    def b_calc(self) -> str:
        c = self.s["calc"]

        def slider(key: str, mn: int, mx: int, val: int, label: str) -> str:
            return (f'<label class="cs"><span>{label}</span><output data-o="{key}"></output>'
                    f'<input type="range" data-i="{key}" min="{mn}" max="{mx}" value="{val}" aria-label="{attr(label)}"></label>')
        cfg = json.dumps({k: c[k] for k in ("win", "lose", "zero", "thr", "never", "min")}, ensure_ascii=False)
        return (f'<figure class="fig calc" data-calc="{attr(cfg)}"><figcaption class="fig-h">{c["h"]}</figcaption>'
                + slider("h", 10, 960, 404, c["hand"]) + slider("r", 1, 480, 109, c["check"]) + slider("w", 0, 100, 39, c["accept"])
                + f'<p class="res" aria-live="polite"></p><div class="fig-c">{esc(typo(c["note"], self.lang))}</div></figure>')

    def b_forecasts(self) -> str:
        out = "".join(
            f'<li><span class="n">{round(100 * f["p"])}%</span><span>{self.inline(f[self.lang])}'
            f'<small><a class="src" href="{attr(f["url"])}" target="_blank" rel="noopener">{self.inline(f["rule_" + self.lang])}</a></small></span></li>'
            for f in self.forecasts)
        return f'<ul class="rows fc">{out}</ul>'

    def b_sources(self) -> str:
        """Таблицу источников собирает сама страница из записей карточек, когда её открывают."""
        parts = [w.format(n=len(self.claims), u=self.source_count()) for w in self.s["sources_head"]]
        head = parts[0] + ", ".join(ru_plural(w) if self.lang == "ru" else w for w in parts[1:])
        return (f'<details data-reg><summary>{head}</summary><div class="tw"></div></details>'
                f'<p class="fig-c"><a class="src" href="claims.json" data-ledger="dataist-{self.q}.csv">{self.s["download"]}</a></p>')

    def source_count(self) -> int:
        return len({s["url"] for x in self.claims.values() for s in Q.sources_of(x)})

    # ── первый экран ─────────────────────────────────────────────────────────

    def band(self) -> str:
        """Сто точек: чёрные — прошлый квартал, оранжевые — прибавка этого, серые — остальное."""
        spec = self.charts["cover"]
        a, b = (round(self.claims[x["claim"]]["value"]) for x in spec["sides"])
        dots = "".join('<i class="a"></i>' if k < a else f'<i class="b" style="--n:{k - a}"></i>' if k < b else "<i></i>" for k in range(100))
        marks = "".join(f'<div style="--c:{-(-v // 5)}"><b>{v}</b>{esc(x[self.lang])}</div>' for v, x in zip((a, b), spec["sides"]))
        label = "; ".join(f"{x[self.lang]}: {self.s['of100'].format(v)}" for v, x in zip((a, b), spec["sides"]))
        return (f'<div class="band"><div class="dots" role="img" aria-label="{attr(label)}">{dots}</div>'
                f'<div class="at" aria-hidden="true">{marks}</div><p class="cap">{esc(typo(self.t(spec, "foot"), self.lang))}</p></div>')

    def meta(self) -> str:
        """Дата, время чтения (1500 знаков по-русски или 230 слов по-английски в минуту), автор."""
        text = re.sub(r"\[([^\]\[]+)\]\([^)\s]+\)", r"\1", self.body)
        n = max(1, round(len(text) / 1500 if self.lang == "ru" else len(text.split()) / 230))
        time = self.s["reading"].format(n=n)
        day = self.front["published"][:10]
        return (f'<time datetime="{day}">{fdate(day, self.lang)}</time><span>{ru_plural(time) if self.lang == "ru" else time}</span>'
                '<a href="https://t.me/andre_dataist" target="_blank" rel="noopener">@andre_dataist</a>')

    def audio(self) -> str:
        """Плеер появляется, когда рядом со страницей лежит audio.mp3."""
        if not (Q.ROOT / self.s["dir"] / self.front["slug"] / "audio.mp3").exists():
            return ""
        return f'<audio controls preload="none" src="audio.mp3" aria-label="{self.s["listen"]}"></audio>'

    # ── страница целиком ─────────────────────────────────────────────────────

    def url(self, lang: str | None = None) -> str:
        lang = lang or self.lang
        slug = self.front["slug"] if lang == self.lang else Q.load_report(self.q, lang)[0]["slug"]
        return f"{SITE}/{STR[lang]['dir']}/{slug}/"

    def popover_data(self) -> dict:
        def when(x: dict) -> str:  # дата нужна, если её нет в подписи источника
            return "" if re.search(r"20\d\d", self.t(x, "who")) else fdate(x["date"], self.lang)
        def more(x: dict) -> list:  # другие ссылки: своё имя, если оно есть, иначе адрес сайта
            return [[m.get(f"name_{self.lang}") or m.get("name") or re.sub(r"^https?://(?:www\.)?([^/]+).*", r"\1", m["url"]), m["url"]]
                    for m in x.get("more", [])]
        order = self.used + [c for c in self.claims if c not in self.used]
        return {c: [self.t(x, "show"), typo(self.t(x, "what"), self.lang), typo(self.t(x, "who"), self.lang), x["quote"], x["grade"],
                    x.get("news") or 0, more(x), when(x), self.t(x, "math"), x["url"]] for c, x in ((c, self.claims[c]) for c in order)}

    def related(self) -> str:
        items = Q.read_json(Q.ROOT / STR[self.lang]["dir"] / "index.json")
        return "".join(
            f'<li><time class="d" datetime="{e["date"]}">{fdate(e["date"], self.lang, short=True)}</time>'
            f'<a href="{attr(e["url"])}">{esc(typo(html.unescape(e["title"]), self.lang))}</a></li>'
            for e in [x for x in items if x["slug"] != self.front["slug"]][:3])

    def render(self) -> str:
        s, f = self.s, self.front
        sub = self.inline(f["sub"])  # подводка раньше текста: реестр идёт в порядке чтения
        content = self.blocks(self.body)
        toc = "".join(f'<a href="#{a}" data-sec="{a}">{t}</a>' for a, t in self.toc)
        other = "en" if self.lang == "ru" else "ru"
        langs = {
            "ru": '<span aria-current="true">RU</span>', "en": '<span aria-current="true">EN</span>'}
        langs[other] = (f'<a href="{self.url(other)}" hreflang="{other}" lang="{other}" '
                        f"onclick=\"try{{localStorage.setItem('dataist_lang','{other}')}}catch(e){{}}\">{other.upper()}</a>")
        home = f"{SITE}/ru/" if self.lang == "ru" else f"{SITE}/"
        title = f"{f['title']}: {f['accent']}"
        fill = {
            "lang": self.lang, "title": attr(title), "kicker": esc(typo(f["kicker"], self.lang)), "headline": esc(typo(f["headline"], self.lang)),
            "sub": sub, "meta": self.meta(), "band": self.band(), "audio": self.audio(), "description": attr(f["description"]),
            "teaser": attr(f["teaser"]), "url": self.url(), "url_ru": self.url("ru"), "url_en": self.url("en"), "site_name": attr(s["site"]),
            "cover_alt": attr(f["cover_alt"]), "published": f["published"], "brand": s["brand"], "toc_label": s["toc"], "close": s["close"],
            "home": s["home"], "theme": s["theme"], "lang_label": s["langs"], "home_url": home, "langs": langs["ru"] + langs["en"],
            "cats": "".join(f'<a href="{home}?cat={k}"{" class=active" if k == "tech" else ""}>{v}</a>' for k, v in s["cats"]),
            "toc": toc, "content": content, "claims": json.dumps(self.popover_data(), ensure_ascii=False).replace("</", "<\\/"),
            "ui": json.dumps({k: s[k] for k in ("open_source", "open_news", "q", "grade", "close")}, ensure_ascii=False),
            "latest": s["latest"], "related": self.related(), "sub_p": esc(typo(s["sub_p"], self.lang)), "sub_b": s["sub_b"],
            "jsonld": json.dumps({
                "@context": "https://schema.org", "@type": "Article", "headline": title, "url": self.url(),
                "mainEntityOfPage": {"@type": "WebPage", "@id": self.url()}, "inLanguage": self.lang,
                "author": {"@type": "Person", "name": "@andre_dataist"},
                "publisher": {"@type": "Organization", "name": "Dataist AI", "logo": {"@type": "ImageObject", "url": f"{SITE}/AIT_logo.png"}},
                "description": f["teaser"], "image": self.url() + "cover.jpg", "datePublished": f["published"][:10]}, ensure_ascii=False, indent=2),
        }
        page = (Q.QROOT / "template.html").read_text(encoding="utf-8")
        left = set(re.findall(r"\{\{([\w]+)\}\}", page)) - set(fill)
        if left:
            sys.exit("template.html: нет значений для " + ", ".join(sorted(left)))
        return re.sub(r"\{\{(\w+)\}\}", lambda m: str(fill[m.group(1)]), page)

    def ledger(self) -> str:
        """Реестр для скачивания. JSON, потому что .csv сайт не отдаёт; в таблицу его превращает сама страница."""
        rows = [[c, self.t(x, "show"), self.t(x, "what"), self.t(x, "who"), x["date"], x["grade"], x["url"],
                 " ".join(m["url"] for m in x.get("more", [])), x["quote"], x.get("calc", ""),
                 f"{SITE}/{x['news']}" if x.get("news") else "", x["checked"]] for c, x in self.claims.items()]
        columns = ["id", "value", "what", "source", "published", "kind", "url", "more_urls", "quote", "calculation",
                   "dataist_news", "checked"]
        return json.dumps({"columns": columns, "rows": rows}, ensure_ascii=False, separators=(",", ":")) + "\n"

    def index_entry(self) -> dict:
        f = self.front
        return {"slug": f["slug"], "title": f"{f['title']}: {f['accent']}", "teaser": f["teaser"], "cover": self.url() + "cover.jpg",
                "url": self.url(), "date": f["published"][:10], "published_at": f["published"], "category": "technology", "source": ""}


def ru_plural(s: str) -> str:
    """«21 новостей» → «21 новость»: число уже в строке, правится слово."""
    forms = {"новостей": ("новость", "новости", "новостей"), "записей": ("запись", "записи", "записей"), "источников": ("источник", "источника", "источников"),
             "минут": ("минута", "минуты", "минут")}
    m = re.match(r"([\d\u00a0 ]+)\s(\w+)(.*)", s)
    if not m or m.group(2) not in forms:
        return s
    n = int(re.sub(r"\D", "", m.group(1)))
    k = 0 if n % 10 == 1 and n % 100 != 11 else 1 if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 2
    return f"{m.group(1)} {forms[m.group(2)][k]}{m.group(3)}"


def build(q: str, apply: bool) -> int:
    for lang in ("ru", "en"):
        page = Page(q, lang)
        out = Q.ROOT / STR[lang]["dir"] / page.front["slug"]
        files = {
            "index.html": page.render(),
            "claims.json": page.ledger(),
            "news.json": json.dumps(Q.pulse_dots(q, lang), ensure_ascii=False, separators=(",", ":")) + "\n",
        }
        if lang == "ru":
            files |= {quarterly_voice.FILES[k]: quarterly_voice.plain(v) + "\n" for k, v in quarterly_voice.load(q).items()}
        index_path = Q.ROOT / STR[lang]["dir"] / "index.json"
        index = Q.read_json(index_path)
        entry = page.index_entry()
        fresh = [entry] + [e for e in index if e["slug"] != entry["slug"]]
        fresh.sort(key=lambda e: e["published_at"], reverse=True)
        for name, text in files.items():
            path = out / name
            state = "новый" if not path.exists() else "без изменений" if path.read_text(encoding="utf-8") == text else "изменится"
            print(f"{path.relative_to(Q.ROOT)}: {len(text.encode()) / 1024:.0f} КБ, {state}")
            if apply:
                out.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
        if fresh != index:
            print(f"{index_path.relative_to(Q.ROOT)}: карточка выпуска {'записана' if apply else 'изменится'}")
            if apply:
                index_path.write_text(json.dumps(fresh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if not (out / "cover.jpg").exists():
            print(f"  нет обложки {out.relative_to(Q.ROOT)}/cover.jpg — node scripts/quarterly_view.js cover {q}")
    return 0
