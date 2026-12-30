"""Графики квартального отчёта: данные → HTML.

Класс Charts подмешан к странице (quarterly_page.Page). Вид графика — метод g_<вид>: он берёт описание
из charts.json, числа из claims.json или series.json и возвращает готовую <figure>.

Линии и заливки рисует растянутый SVG, точки и подписи — обычный HTML с координатами в процентах.
Поэтому рисунок один на все экраны: SVG тянется, а буквы и точки не сплющиваются. Подписи, которым
на узком графике тесно, помечены классом wo (только широкий), их замена — классом no (только узкий).
Числа для подсказок и таблицы лежат в <script type="application/json"> внутри графика, их читает страница.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re

import quarterly as Q

NB = "\u00a0"

# где страна стоит на карте из плиток (столбец, строка) и как называется
COUNTRIES = {
    "NO": (4, 0, "Норвегия", "Norway"), "SE": (5, 0, "Швеция", "Sweden"), "FI": (6, 0, "Финляндия", "Finland"),
    "DK": (4, 1, "Дания", "Denmark"), "EE": (6, 1, "Эстония", "Estonia"),
    "IE": (0, 2, "Ирландия", "Ireland"), "NL": (3, 2, "Нидерланды", "Netherlands"), "DE": (4, 2, "Германия", "Germany"),
    "LT": (6, 2, "Литва", "Lithuania"), "LV": (7, 1, "Латвия", "Latvia"), "PL": (5, 2, "Польша", "Poland"),
    "BE": (2, 3, "Бельгия", "Belgium"), "LU": (3, 3, "Люксембург", "Luxembourg"), "CZ": (4, 3, "Чехия", "Czechia"),
    "SK": (5, 3, "Словакия", "Slovakia"), "MD": (7, 3, "Молдавия", "Moldova"), "RO": (6, 3, "Румыния", "Romania"),
    "FR": (2, 4, "Франция", "France"), "AT": (4, 4, "Австрия", "Austria"), "HU": (5, 4, "Венгрия", "Hungary"),
    "RS": (6, 4, "Сербия", "Serbia"), "BG": (7, 4, "Болгария", "Bulgaria"),
    "PT": (0, 5, "Португалия", "Portugal"), "ES": (1, 5, "Испания", "Spain"), "IT": (3, 5, "Италия", "Italy"),
    "SI": (4, 5, "Словения", "Slovenia"), "HR": (5, 5, "Хорватия", "Croatia"), "ME": (6, 5, "Черногория", "Montenegro"),
    "TR": (8, 5, "Турция", "Türkiye"), "MT": (3, 6, "Мальта", "Malta"), "AL": (6, 6, "Албания", "Albania"),
    "EL": (7, 6, "Греция", "Greece"), "CY": (8, 6, "Кипр", "Cyprus"),
}


def n1(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".") if v % 1 else str(int(v))


def whole(v: float) -> int:
    """Округление, как в школе: 32,5 → 33."""
    return math.floor(v + .5)


def day(iso: str) -> int:
    return dt.date.fromisoformat(iso).toordinal()


def spread(ys: list[float], gap: float, lo: float = 0, hi: float = 100) -> list[float]:
    """Раздвинуть подписи по высоте: порядок прежний, соседние не ближе gap, за край не выходят."""
    order, out = sorted(range(len(ys)), key=lambda i: ys[i]), list(ys)
    for _ in range(400):
        for a, b in zip(order, order[1:]):
            if (d := gap - (out[b] - out[a])) > 1e-6:
                out[a] -= d / 2
                out[b] += d / 2
        if order and out[order[0]] < lo:
            out[order[0]] = lo
        if order and out[order[-1]] > hi:
            out[order[-1]] = hi
    return [round(v, 2) for v in out]


class Plot:
    """Поле графика: x и y в процентах, ноль слева вверху."""

    def __init__(self, lo: float, hi: float, log: bool = False) -> None:
        self.f = math.log if log else float
        self.lo, self.hi, self.scale = self.f(lo), self.f(hi), [lo, hi] + ([1] if log else [])
        self.shapes: list[str] = []
        self.marks: list[str] = []
        self.ticks: list[str] = []

    def y(self, v: float) -> float:
        return round(100 * (self.hi - self.f(v)) / (self.hi - self.lo), 2)

    def points(self, xs: list[float], vs: list[float]) -> str:
        return "L".join(f"{n1(10 * x)} {n1(10 * self.y(v))}" for x, v in zip(xs, vs))

    def line(self, xs: list[float], vs: list[float], cls: str = "", extra: str = "") -> None:
        self.shapes.append(f'<path class="l {cls}"{extra} d="M{self.points(xs, vs)}"/>')

    def fill(self, xs: list[float], top: list[float], bottom: list[float], cls: str = "") -> None:
        """Заливка между двумя линиями."""
        self.shapes.append(f'<path class="f {cls}" d="M{self.points(xs, top)}L{self.points(xs[::-1], bottom[::-1])}Z"/>')

    def grid(self, v: float, label: str = "", cls: str = "") -> None:
        self.marks.insert(0, f'<i class="gl {cls}" style="top:{self.y(v)}%">' + (f"<b>{label}</b>" if label else "") + "</i>")

    def tick(self, x: float, label: str, cls: str = "") -> None:
        side = "s" if x < 4 else "e" if x > 96 and "mid" not in cls else ""
        self.ticks.append(f'<span class="{side} {cls}" style="left:{n1(x)}%">{label}</span>')

    def dot(self, x: float, v: float, cls: str = "") -> None:
        self.marks.append(f'<i class="dt {cls}" style="left:{n1(x)}%;top:{self.y(v)}%"></i>')

    def text(self, x: float, top: float, body: str, cls: str = "") -> None:
        """Подпись. cls: s, e — от точки вправо, влево; u, d — над, под; без букв — по центру. top в процентах."""
        self.marks.append(f'<span class="tx {cls}" style="left:{n1(x)}%;top:{n1(top)}%">{body}</span>')

    def post(self, x: float, label: str, cls: str = "") -> None:
        """Вертикальная отметка: событие, с которым сравнивают."""
        self.marks.append(f'<i class="pst {cls}" style="left:{n1(x)}%"><b>{label}</b></i>')

    def html(self, spec: dict, cls: str = "") -> str:
        h, g = spec.get("height", [340, 260]), spec.get("gutter")
        gap = f";--g:{g[1]}px;--gw:{g[0]}px" if g else ""  # место под подписи справа: на широком графике и на узком
        left = f';--gl:{spec["left"]}px' if spec.get("left") else ""
        svg = f'<svg viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true">{"".join(self.shapes)}</svg>'
        axis = f'<div class="xl" aria-hidden="true">{"".join(self.ticks)}</div>' if self.ticks else ""
        return (f'<div class="pl {cls}" style="--h:{h[0]}px;--m:{h[1]}px{gap}{left}"><div class="ar">{svg}{"".join(self.marks)}</div>{axis}</div>')


class Charts:
    """Методы страницы, которые рисуют. Всё остальное (числа, ссылки, строки) даёт Page."""

    # ── общее ────────────────────────────────────────────────────────────────

    def chart(self, names: str) -> str:
        """«::: chart a» — один график, «::: chart a b» — два рядом."""
        figs = [getattr(self, "g_" + self.charts[n]["type"])(self.filled(self.charts[n]) | {"id": n}) for n in names.split()]
        return figs[0] if len(figs) == 1 else f'<div class="duo">{"".join(figs)}</div>'

    def filled(self, spec: dict) -> dict:
        """Подставить в подписи числа, которые считает скрипт: «в {x} раза», а в fill — "x": "nvd / nvd-25"."""
        def short(v) -> str:  # от десяти — целое, меньше — до десятых
            return v if isinstance(v, str) else self.num(whole(v)) if v >= 10 else re.sub(r"[.,]0$", "", self.num(v))
        said = {k: short(Q.worked_out(rule, self.claims, self.series)) for k, rule in spec.get("fill", {}).items()}

        def put(x):
            if isinstance(x, str):
                return re.sub(r"\{(\w+)\}", lambda m: said.get(m.group(1), m.group(0)), x)
            return {k: put(v) for k, v in x.items()} if isinstance(x, dict) else [put(v) for v in x] if isinstance(x, list) else x
        return put(spec) if said else spec

    def figure(self, spec: dict, inner: str, data: dict | None = None, live: bool = False) -> str:
        """Рамка любого графика: заголовок, рисунок, пояснение, источник и те же данные таблицей.

        data — числа для подсказок и таблицы: x — подписи (l — списком, m — первый месяц), s — ряды [имя, значения, цвет],
        u — вид числа («#%», «$#»), d — знаков после запятой, y — пределы шкалы, px — где точки стоят по ширине.
        """
        self.forms.append(spec["type"])
        sub, note, src = self.t(spec, "sub"), self.t(spec, "note"), spec.get("source", [])
        links = ", ".join(self.link(self.t(x, ""), x["url"]) for x in src)
        foot = " ".join(x for x in (self.inline(note), f"{self.s['source']}: {links}." if links else "") if x)
        table = f'<details class="tbl"><summary>{self.s["table"]}</summary><div class="tw"></div></details>' if data else ""
        script = "<script type=\"application/json\">" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>" if data else ""
        side = f' {spec["size"]}' if spec.get("size") else ""
        return (f'<figure class="fig{side}{" live" if live else ""}" id="g-{spec["id"]}">'
                f'<figcaption><div class="fig-h">{self.inline(self.t(spec, "title"))}</div>'
                + (f'<div class="fig-s">{self.inline(sub)}</div>' if sub else "") + f"</figcaption>{inner}{self.foot(foot, table)}{script}</figure>")

    def foot(self, text: str, table: str = "") -> str:
        """Под рисунком в одну строку: пояснение с источником и ссылка на таблицу."""
        return '<div class="fig-f">' + (f'<div class="fig-c">{text}</div>' if text else "") + table + "</div>" if text or table else ""

    def data(self, path: str):
        """Ряд из series.json: «btos/by_wave»."""
        node = self.series
        for key in path.split("/"):
            node = node[key]
        return node

    def month(self, iso: str) -> str:
        """Подпись месяца на оси: «янв 2026», «окт»."""
        return self.s["mon"][int(iso[5:7])] + (f" {iso[:4]}" if iso[5:7] == "01" else "")

    def said(self, r: dict, key: str = "claim", cls: str = "") -> str:
        """Число из реестра со ссылкой на источник."""
        return self.claim_link(self.t(self.claims[r[key]], "show"), r[key], cls)

    def legend(self, items: list[tuple[str, str]]) -> str:
        return '<div class="lgd">' + "".join(f'<span><i class="{c}"></i>{self.inline(t)}</span>' for c, t in items) + "</div>"

    # ── доли ─────────────────────────────────────────────────────────────────

    def g_bars(self, spec: dict) -> str:
        """Полосы от нуля до ста, группы рядом. Число стоит у конца полосы, серого остатка нет."""
        def row(r: dict) -> str:
            sub = self.t(r, "sub")
            return (f'<div class="br{" hot" if r.get("hot") else ""}"><div class="br-l">{self.inline(self.t(r, ""))}'
                    + (f"<small>{self.inline(sub)}</small>" if sub else "") + "</div>"
                    f'<div class="br-t"><i style="--v:{n1(self.claims[r["claim"]]["value"])}"></i><b>{self.said(r)}</b></div></div>')
        groups = "".join(f'<div><div class="br-g">{self.inline(self.t(g, ""))}</div>{"".join(map(row, g["rows"]))}</div>' for g in spec["groups"])
        return self.figure(spec, f'<div class="brs">{groups}</div>')

    def g_stairs(self, spec: dict) -> str:
        """Лестница: столбики от высокого к низкому, вопрос под каждым. На телефоне ложится набок."""
        out = "".join(
            f'<li style="--v:{n1(self.claims[r["claim"]]["value"])}"><span class="sr-b"><i></i><b>{self.said(r)}</b></span>'
            f'<span class="sr-l">{self.inline(self.t(r, ""))}<small>{self.inline(self.t(r, "sub"))}</small></span></li>' for r in spec["rows"])
        return self.figure(spec, f'<ol class="sr">{out}</ol>')

    def g_scale(self, spec: dict) -> str:
        """Одна шкала от 0 до 100: где на ней стоит каждый ответ. Подписи раздвинуты, к своей точке ведёт линия."""
        height, rows = spec.get("height", 470), sorted(spec["rows"], key=lambda r: -self.claims[r["claim"]]["value"])
        ys = [100 - self.claims[r["claim"]]["value"] for r in rows]
        at = spread(ys, 100 * 43 / height, 100 * 14 / height, 100 - 100 * 14 / height)
        k = height / 100
        lines = "".join(f'<path class="l {"" if r.get("official") else "g"}" d="M0 {n1(y * k)}L30 {n1(a * k)}"/>' for r, y, a in zip(rows, ys, at))
        dots = "".join(f'<i class="dt {"" if r.get("official") else "h"}" style="top:{n1(y)}%"></i>' for r, y in zip(rows, ys))
        text = "".join(f'<div class="sc-l" style="top:{a}%"><b>{self.said(r)}</b> {self.inline(self.t(r, ""))}<small>{self.inline(self.t(r, "sub"))}</small></div>'
                       for r, a in zip(rows, at))
        marks = "".join(f'<span class="sc-t" style="top:{100 - v}%">{v}%</span>' for v in (0, 25, 50, 75, 100))
        legend = self.legend([("k", self.t(spec, "yes")), ("h", self.t(spec, "no"))])
        return self.figure(spec, f'{legend}<div class="sc" style="height:{height}px">{marks}<svg width="30" height="{height}" aria-hidden="true">{lines}</svg>{dots}{text}</div>')

    def g_flow(self, spec: dict) -> str:
        """Малая доля одних — большая доля другого: две полосы и расширяющаяся связь между ними."""
        a, b = (self.claims[c]["value"] if isinstance(c, str) else c for c in (spec["from"], spec["to"]))
        shape = (f'<path class="f g" d="M0 0H1000V150H0Z"/><path class="f g" d="M0 850H1000V1000H0Z"/><path class="f a" d="M0 150H{n1(10 * a)}L{n1(10 * b)} 850H0Z"/>'
                 f'<path class="f o" d="M0 0H{n1(10 * a)}V150H0Z"/><path class="f o" d="M0 850H{n1(10 * b)}V1000H0Z"/>')
        top = f'<div class="fl"><b>{self.inline(self.t(spec, "a"))}</b><span>{self.inline(self.t(spec, "rest_a"))}</span></div>'
        low = f'<div class="fl"><b style="width:{n1(b)}%">{self.inline(self.t(spec, "b"))}</b><span>{self.inline(self.t(spec, "rest_b"))}</span></div>'
        svg = f'<svg viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true">{shape}</svg>'
        rows = {"l": [self.t(spec, "row_a"), self.t(spec, "row_b")], "s": [[self.t(spec, "head"), [a, b]]], "u": "#%"}
        return self.figure(spec, f'<div class="flow">{top}<div class="ar" style="--h:{spec.get("height", 190)}px;--m:{spec.get("height", 190)}px">{svg}</div>{low}</div>', rows)

    def g_squares(self, spec: dict) -> str:
        """Квадрат в квадрате: площадь — доля. В строке два квадрата: было и стало или сделали и выбрали."""
        body = ""
        for r in spec["rows"]:
            cells = "".join(f'<div><small>{self.inline(self.t(r, k))}</small><div class="sq-b"><i style="width:{n1(10 * math.sqrt(self.claims[r["claim_" + k]]["value"]))}%"></i></div>'
                            f'<b>{self.said(r, "claim_" + k)}</b></div>' for k in ("from", "to"))
            body += f'<div class="sq-r"><span class="sq-l">{self.inline(self.t(r, ""))}</span>{cells}</div>'
        return self.figure(spec, f'<div class="sq">{body}</div>')

    def g_units(self, spec: dict) -> str:
        """Каждая фигурка — одна штука. У группы подпись и клетки: класс цвета и сколько их; n — крупное число перед подписью."""
        out = ""
        for g in spec["groups"]:
            cells = "".join(f'<i class="{c}"></i>' * n for c, n in g["cells"])
            big = f'<b>{self.said(g, "n") if g["n"] else 0}</b>' if "n" in g else ""
            out += f'<div class="un-l{" big" if big else ""}">{big}<span>{self.inline(self.t(g, ""))}</span></div>' + (f'<div class="un {spec["mark"]}" aria-hidden="true">{cells}</div>' if cells else "")
        legend = self.legend([(x["c"], self.t(x, "")) for x in spec["legend"]]) if spec.get("legend") else ""
        return self.figure(spec, legend + out)

    # ── линии ────────────────────────────────────────────────────────────────

    def g_step(self, spec: dict) -> str:
        """Рекорд: держится, пока его не побьют. Оранжевое — этот квартал, пустая точка в ряд не входит."""
        x0, x1 = day(spec["from"]), day(spec["to"])
        X = lambda iso: round(100 * (day(iso) - x0) / (x1 - x0), 2)
        rows = sorted((p for p in spec["points"] if not p.get("aside")), key=lambda p: p["x"])
        val = lambda p: self.claims[p["claim"]]["value"]
        plot, now = Plot(0, spec["max"]), X(spec["now"])
        for v in spec["ticks"]:
            plot.grid(v, f"{v}%")
        old, new, last = [], [], None
        for p in rows:
            x = X(p["x"])
            if x > now and not new:
                old.append((now, last))
                new.append((now, last))
            part = new if x > now else old
            part += ([(x, last)] if last is not None else []) + [(x, val(p))]
            last = val(p)
        new.append((100, last))
        for part, cls in ((old, "k"), (new, "a")):
            xs, vs = zip(*part)
            plot.fill(list(xs), list(vs), [0] * len(xs), "g" if cls == "k" else "a")
            plot.line(list(xs), list(vs), cls)
        for m in spec["months"]:
            plot.tick(X(m + "-01"), self.month(m), "" if m[5:] in ("01", "07") else "wo")
        for p in spec["points"]:
            x, v, aside = X(p["x"]), val(p), p.get("aside")
            plot.dot(x, v, "h" if aside else "a" if x > now else "")
            if p.get("label"):
                name = f'<b>{self.said(p)}</b>{"<br>" if aside else " "}<span class="{"" if p.get("always") else "wo"}">{self.inline(self.t(p, "name") or self.t(p, ""))}</span>'
                plot.text(x, plot.y(v), name, p["label"] + (" flat" if aside else ""))
        data = {"l": [f"{self.t(p, '')}, {self.date(p['x'])}" for p in rows], "px": [X(p["x"]) for p in rows], "y": plot.scale,
                "s": [[self.t(spec, "what"), [val(p) for p in rows], "a"]], "u": "#%", "d": 1}
        return self.figure(spec, plot.html(spec), data, True)

    def g_scatter(self, spec: dict) -> str:
        """Точки на логарифмической шкале с промежутком, в который попадает истинное значение."""
        rows, trend = self.data(spec["series"])["models"], self.data(spec["series"])["trend"]
        x0, x1 = day(spec["from"]), day(spec["to"])
        X = lambda iso: round(100 * (day(iso) - x0) / (x1 - x0), 2)
        plot = Plot(*spec["limits"], log=True)
        for t in spec["ticks"]:
            plot.grid(t["v"], self.t(t, ""))
        plot.line([X(d) for d, _ in trend], [v for _, v in trend], "d")
        for _, d, _, lo, hi in rows:
            plot.line([X(d)] * 2, [lo, hi], "g")
        for y in range(int(spec["from"][:4]), int(spec["to"][:4]) + 1):
            if X(f"{y}-01-01") >= 0:
                plot.tick(X(f"{y}-01-01"), str(y))
        hot = max(rows, key=lambda r: r[2])
        for r in sorted(rows, key=lambda r: r is hot):  # лучшая — поверх остальных
            plot.dot(X(r[1]), r[2], "a" if r is hot else "")
        for name, lab in spec["labels"].items():
            r = next(r for r in rows if r[0] == name)
            plot.text(X(r[1]), plot.y(r[2]), self.inline(self.t(lab, "")), lab["at"])
        data = {"l": [f"{r[0]}, {self.date(r[1])}" for r in rows], "px": [X(r[1]) for r in rows], "y": plot.scale, "u": "t", "near": 1,
                "s": [[self.t(spec, "what"), [r[2] for r in rows], "a"]] + [[self.t(spec, k), [r[i] for r in rows], "-"] for k, i in (("low", 3), ("high", 4))]}
        return self.figure(spec, plot.html(spec), data, True)

    def g_lines(self, spec: dict) -> str:
        """Несколько рядов по месяцам. hot — тот, за которым следим; имя и последнее значение стоят у конца линии."""
        src = self.data(spec["series"])
        rows = [(r, src["monthly"][r["key"]]) for r in spec["rows"]]
        n = len(rows[0][1])
        xs, plot = [round(100 * i / (n - 1), 2) for i in range(n)], Plot(*spec["limits"])
        for v in spec["ticks"]:
            plot.grid(v, f"{v}{spec.get('unit', '')}", "k" if v == spec.get("base") else "")
        start = dt.date.fromisoformat(src["from"] + "-01")
        at = lambda iso: round(100 * ((int(iso[:4]) - start.year) * 12 + int(iso[5:7]) - start.month) / (n - 1), 2)
        for y in range(start.year + (start.month > 1), start.year + 9):
            if 0 <= at(f"{y}-01") <= 100:
                plot.tick(at(f"{y}-01"), str(y), "wo" if spec.get("thin") and y % 2 else "")
        if spec.get("post"):
            plot.post(at(spec["post"]["x"]), self.inline(self.t(spec["post"], "")))
        for r, vs in sorted(rows, key=lambda x: bool(x[0].get("hot"))):
            plot.line(xs, vs, "a" if r.get("hot") else "k" if r.get("name", True) and not spec.get("calm") else "g")
        named = [(r, vs) for r, vs in rows if self.t(r, "")]
        for (r, vs), y in zip(named, spread([plot.y(vs[-1]) for _, vs in named], 100 * 21 / spec["height"][0], 2, 98)):
            name, value = self.inline(self.t(r, "")), f"<b>{self.said(r) if r.get('claim') else self.num(vs[-1])}</b>"
            plot.text(100, y, f"{value}<br>{name}" if spec.get("stack") else f"{name} {value}", "s hot" if r.get("hot") else "s")
        data = {"m": src["from"], "y": plot.scale, "u": "#" + spec.get("unit", ""), "d": 1,
                "s": [[self.t(r, "full") or self.t(r, ""), vs, "a" if r.get("hot") else ""] for r, vs in rows]}
        return self.figure(spec, plot.html(spec), data, True)

    def g_gap(self, spec: dict) -> str:
        """Год назад и сейчас по группам: разрыв между линиями и есть прирост."""
        src = self.data(spec["series"])
        groups, plot = list(src["ages"].values()), Plot(0, spec["max"])
        n = len(groups)
        xs = [round(100 * (i + .5) / n, 2) for i in range(n)]
        old, new = ([g[k] for g in groups] for k in (0, 1))
        for v in spec["ticks"]:
            plot.grid(v)
        plot.fill(xs, new, old, "a")
        plot.line(xs, old, "g")
        plot.line(xs, new, "a")
        for x, a, b, name in zip(xs, old, new, spec["names"]):
            plot.dot(x, a, "g")
            plot.dot(x, b, "a")
            plot.text(x, plot.y(b), f"<b>{whole(b)}%</b>", "u uprt")  # линия идёт вниз: сверху свободно справа, снизу слева
            plot.text(x, plot.y(a), f"{whole(a)}%", "d dnlt")
            plot.ticks.append(f'<span style="left:{x}%">{name}</span>')
        for i in spec.get("mark", []):
            plot.text(xs[i], (plot.y(old[i]) + plot.y(new[i])) / 2, f"<b>+{whole(new[i] - old[i])}</b>", "flat")
        legend = self.legend([("g", src["years"][0]), ("a", src["years"][1])])
        data = {"l": [self.t(spec, "age").format(x) for x in spec["names"]], "px": xs, "y": plot.scale, "u": "#%", "d": 1,
                "s": [[src["years"][0], old, "g"], [src["years"][1], new, "a"]]}
        return self.figure(spec, legend + plot.html(spec), data, True)

    def g_area(self, spec: dict) -> str:
        """Две суммы по кварталам и разница между ними: серая, пока денег хватает, оранжевая, когда нет."""
        rows = self.data(spec["series"])
        n = len(rows)
        xs, spent, earned = [100 * i / (n - 1) for i in range(n)], [r[1] for r in rows], [r[2] for r in rows]
        plot = Plot(0, spec["max"])
        for v in spec["ticks"]:
            plot.grid(v, self.t(spec, "tick").format(v) if v else "")
        px, top, low = [], [], []
        for i in range(n):  # серая полоса идёт до точки, где линии сходятся, оранжевая — после неё
            px.append(xs[i]), top.append(max(spent[i], earned[i])), low.append(min(spent[i], earned[i]))
            if i + 1 < n and (earned[i] - spent[i]) * (earned[i + 1] - spent[i + 1]) < 0:
                k = (earned[i] - spent[i]) / ((earned[i] - spent[i]) - (earned[i + 1] - spent[i + 1]))
                x, v = xs[i] + k * (xs[i + 1] - xs[i]), spent[i] + k * (spent[i + 1] - spent[i])
                plot.fill(px + [x], top + [v], low + [v], "g" if earned[i] > spent[i] else "o")
                px, top, low = [x], [v], [v]
        plot.fill(px, top, low, "g" if earned[-1] > spent[-1] else "o")
        plot.line(xs, earned, "k")
        plot.line(xs, spent, "a")
        for i, r in enumerate(rows):
            if r[0][5:7] == "03":
                plot.tick(xs[i], r[0][:4], "" if int(r[0][:4]) % 4 == 0 else "wo")
        for p in spec.get("posts", []):
            i = next(i for i, r in enumerate(rows) if r[0] >= p["x"])
            before = day(rows[i - 1][0])
            plot.post(xs[i - 1] + (xs[i] - xs[i - 1]) * (day(p["x"]) - before) / (day(rows[i][0]) - before), self.inline(self.t(p, "")), "wo")
        ends = spread([plot.y(spent[-1]), plot.y(earned[-1])], 100 * 42 / spec["height"][1])
        for y, k, cls in ((ends[0], "spent", " hot"), (ends[1], "earned", "")):
            plot.text(100, y, f'<b>{self.said(spec, "claim_" + k)}</b><br>{self.inline(self.t(spec, k))}', "s" + cls)
        data = {"l": [self.quarter_of(r[0]) for r in rows], "y": plot.scale, "u": self.t(spec, "tick").replace("{}", "#"), "d": 1,
                "s": [[self.t(spec, "spent"), spent, "a"], [self.t(spec, "earned"), earned, ""]]}
        return self.figure(spec, plot.html(spec, "big" if spec.get("big") else ""), data, True)

    def g_price(self, spec: dict) -> str:
        """Цена по дням и события, рядом с которыми она менялась."""
        rows = [r for r in self.data(spec["series"]) if r[0] <= spec.get("to", "9999")]
        x0, x1 = day(rows[0][0]), day(rows[-1][0])
        X = lambda iso: round(100 * (day(iso) - x0) / (x1 - x0), 2)
        xs, vs, price = [X(d) for d, _ in rows], [v for _, v in rows], dict(rows)
        plot = Plot(*spec["limits"])
        for v in spec["ticks"]:
            plot.grid(v, f"${v}")
        plot.line(xs, vs, "a")
        for m in spec["months"]:
            plot.tick(X(m + "-01"), self.month(m))
        for p in spec["points"]:
            plot.dot(X(p["x"]), price[p["x"]], "")
            plot.text(X(p["x"]), plot.y(price[p["x"]]), self.inline(self.t(p, "")) or f"<b>${whole(price[p['x']])}</b>", p["at"])
        data = {"l": [self.date(d, True) for d, _ in rows], "px": xs, "y": plot.scale, "u": "$#", "d": 2, "s": [[self.t(spec, "what"), vs, "a"]]}
        return self.figure(spec, plot.html(spec), data, True)

    def g_wave(self, spec: dict) -> str:
        """Длинный ряд по месяцам сплошным силуэтом; оранжевый — последний год."""
        src = self.data(spec["series"])
        vs, n = src["monthly"], len(src["monthly"])
        y0, m0 = int(src["from"][:4]), int(src["from"][5:7])
        at = lambda y, m=1: 100 * ((y - y0) * 12 + m - m0) / n
        plot, tail = Plot(0, spec["max"]), n - int(src["to"][5:7])
        for v in spec["ticks"]:
            plot.grid(v, self.t(spec, "tick").format(v // 1000) if v else "0")
        for a, b, cls in ((0, tail, "k"), (tail, n, "o")):
            d = "".join(f"V{n1(10 * plot.y(vs[i]))}H{n1(1000 * (i + 1) / n)}" for i in range(a, b))
            plot.shapes.append(f'<path class="f {cls}" d="M{n1(1000 * a / n)} 1000{d}V1000Z"/>')
        for y in range(y0 + 5 - y0 % 5, int(src["to"][:4]) + 1, 5):
            plot.tick(at(y), str(y), "wo" if y % 10 else "")
        for p in spec["points"]:
            i = (int(p["x"][:4]) - y0) * 12 + int(p["x"][5:7]) - m0
            plot.text(100 * (i + .5) / n, plot.y(vs[i]), self.inline(self.t(p, "").replace("{v}", self.num(vs[i]))), p["at"])
            if "far" in p["at"]:  # к вынесенной подписи ведёт чёрточка
                plot.marks.append(f'<i class="ld" style="left:{n1(100 * (i + .5) / n)}%;top:{plot.y(vs[i])}%"></i>')
        data = {"m": src["from"], "c": 1, "y": plot.scale, "u": "#", "s": [[self.t(spec, "what"), vs, "a"]]}
        return self.figure(spec, plot.html(spec), data, True)

    # ── столбики, клетки, карта ──────────────────────────────────────────────

    def g_columns(self, spec: dict) -> str:
        """Столбик на месяц, по три в квартале, над кварталом — сумма. Пустые столбики ещё растут."""
        src = self.data(spec["series"])
        vs, top, open_from = src["monthly"], max(src["monthly"]), len(src["monthly"]) - spec.get("open", 0)
        out = ""
        for k in range(0, len(vs), 3):
            cells = "".join(f'<i class="{"h" if i >= open_from else ""}" style="height:{n1(100 * vs[i] / top)}%"></i>' for i in range(k, k + 3))
            total = next((self.said(r) for r in spec["totals"] if r["at"] == k // 3), self.num(sum(vs[k:k + 3])))
            out += (f'<div class="cl-q"><span class="cl-b">{cells}</span><b class="{"dim" if k >= open_from else ""}">{total}</b>'
                    f'<small>{self.s["q_short"].format(n=k // 3 % 4 + 1, y="").strip()}</small></div>')
        years = "".join(f"<span>{y}</span>" for y in range(int(src["from"][:4]), int(src["from"][:4]) + len(vs) // 12))
        data = {"m": src["from"], "u": "#", "s": [[self.t(spec, "what"), vs]]}
        return self.figure(spec, f'<div class="cl">{out}</div><div class="cl-y">{years}</div>', data)

    def g_heat(self, spec: dict) -> str:
        """Строка — отрасль, клетка — одна волна опроса. Чем гуще цвет, тем больше фирм с ИИ; оранжевые строки (hot) — те, о которых речь."""
        src = self.data(spec["series"])
        n, mean = len(src["ready"]), lambda v: sum(v) / len(v)
        rows = sorted(((r, src["by_wave"][r["key"]]) for r in spec["rows"]), key=lambda x: -mean(x[1][-4:]))
        months, seen = "", set()
        for i, d in enumerate(src["starts"]):
            if d[:7] not in seen and (seen or int(d[8:]) < 15):
                months += f'<span class="{"wo" if len(seen) % 3 != 1 else ""}" style="grid-column:{i + 1}/span 2">{self.month(d).split()[0]}</span>'
            seen.add(d[:7])
        body = ""
        for r, vs in rows:
            hot = r["key"] in spec["hot"]
            tone = 1.9 if hot else .62  # чёрное заметнее оранжевого, поэтому густота разная
            cells = "".join(f'<i style="opacity:{min(1, max(.05, v / spec["max"] * tone)):.2f}"></i>'.replace("0.", ".") for v in vs)
            was, now = (whole(mean(x)) for x in (vs[:4], vs[-4:]))
            body += (f'<div class="ht-r{" hot" if hot else ""}"><span class="ht-l">{self.inline(self.t(r, ""))}</span><span class="ht-c">{cells}</span>'
                     f'<span class="ht-v">{was}{NB}→{NB}<b>{now}%</b></span></div>')
        two = [dt.date.fromisoformat(d) for d in src["starts"]]
        data = {"l": [self.span(a, a + dt.timedelta(13)) for a in two], "u": "#%", "d": 1, "s": [[self.t(r, ""), vs] for r, vs in rows]}
        return self.figure(spec, f'<div class="ht" style="--n:{n}"><div class="ht-x" aria-hidden="true">{months}</div>{body}</div>', data)

    def g_tiles(self, spec: dict) -> str:
        """Карта из одинаковых плиток, чтобы маленькие страны не терялись, и линии всех стран рядом."""
        src, name = self.data(spec["series"]), 2 if self.lang == "ru" else 3
        years, last = src["years"], len(src["years"]) - 1
        xs = [round(100 * (int(y) - int(years[0])) / (int(years[-1]) - int(years[0])), 2) for y in years]
        rows = {k: v for k, v in src["countries"].items() if k in COUNTRIES}
        lost = [k for k in src["countries"] if k not in COUNTRIES and k not in ("EA", "EU27_2020")]
        if lost:
            raise ValueError("Нет места на карте: " + ", ".join(lost))
        tiles = "".join(
            f'<button type="button" data-k="{k}" style="grid-area:{COUNTRIES[k][1] + 1}/{COUNTRIES[k][0] + 1}" aria-label="{COUNTRIES[k][name]}: {self.num(v[last])}%">'
            f'<i style="--o:{v[last] / spec["max"]:.2f}"></i><b>{"GR" if k == "EL" else k}</b><span>{whole(v[last])}</span></button>' for k, v in rows.items())
        plot, eu = Plot(0, spec["max"]), src["countries"]["EU27_2020"]
        for v in spec["ticks"]:
            plot.grid(v, f"{v}%")
        for k, v in rows.items():
            have = [(x, y) for x, y in zip(xs, v) if y is not None]
            if len(have) > 1:
                plot.line(*map(list, zip(*have)), "g", f' data-k="{k}"')
        plot.line(xs, eu, "k")
        plot.text(100, plot.y(eu[-1]), f"<b>{self.num(eu[-1])}%</b><br>{self.t(spec, 'eu')}", "s")
        low = rows[spec["low"]][-1]
        plot.text(100, plot.y(low), f"<b>{whole(low)}%</b><br>{COUNTRIES[spec['low']][name]}", "s eu-lo")
        plot.marks.append('<span class="tx s hot eu-n" style="left:100%"></span>')
        for x, y in zip(xs, years):
            plot.tick(x, y, "wo mid" if y in ("2023", "2025") else "mid")
        buttons = "".join(f'<button type="button" aria-pressed="{"true" if i == last else "false"}">{y}</button>' for i, y in enumerate(years))
        data = {"l": years, "px": xs, "y": plot.scale, "u": "#%", "d": 1, "on": spec["on"], "max": spec["max"],
                "s": [[COUNTRIES[k][name], v, k] for k, v in sorted(rows.items(), key=lambda x: -x[1][last])] + [[self.t(spec, "eu"), eu, "EU"]]}
        inner = (f'<div class="eu"><div class="eu-m"><div class="yr" role="group" aria-label="{self.t(spec, "year")}">{buttons}</div><div class="tm">{tiles}</div></div>'
                 f'<div class="eu-l">{plot.html(spec)}</div></div>')
        return self.figure(spec, inner, data)

    # ── таблица с отметками ──────────────────────────────────────────────────

    def matrix(self, caption: str, body: str) -> str:
        """Таблица, где клетка начинается с отметки: + да, ~ отчасти, - нет, ? неизвестно."""
        rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in body.strip().split("\n")]
        rows = [r for r in rows if not all(set(c) <= set(":-") for c in r)]
        words, out = {"+": ("y", self.s["yes"]), "~": ("half", self.s["part"]), "-": ("n", self.s["no"]), "?": ("u", self.s["unknown"])}, ""
        for r in rows[1:]:
            name, _, who = r[0].partition(" / ")
            out += f'<tr><th scope="row">{self.inline(name)}<small>{self.inline(who)}</small></th>'
            for k, c in enumerate(r[1:], 1):
                mark, text = c[0], c[1:].strip()
                cls, word = words[mark]
                out += (f'<td><div><i class="mk {cls}" role="img" aria-label="{word}"></i><span class="mx-h">{self.inline(rows[0][k])}</span>'
                        f'<span>{self.inline(text)}</span></div></td>')
            out += "</tr>"
        head = "".join(f'<th scope="col">{self.inline(c)}</th>' for c in rows[0])
        legend = self.legend([("mk y", self.s["yes"]), ("mk half", self.s["part"]), ("mk n", self.s["no"]), ("mk u", self.s["unknown"])])
        self.forms.append("matrix")
        return (f'<figure class="fig" id="g-matrix"><figcaption><div class="fig-h">{self.inline(caption)}</div></figcaption>{legend}'
                f'<table class="mx"><thead><tr>{head}</tr></thead><tbody>{out}</tbody></table></figure>')
