"""Речь квартального отчёта: пять роликов, которые подряд складываются в одну речь.

Источник — quarterly/<квартал>/voice.ru.md. Раздел `## 1. Название {#reel1}` — один ролик:
* обычные абзацы звучат всегда;
* строка `> ролик:` звучит, только когда ролик идёт отдельно (вопрос зрителю в конце);
* строка `> речь:` звучит, только когда всё читают подряд (переход к следующей части);
* `### Титры` — надписи для монтажа: слова, на которых надпись появляется | сама надпись;
* `### Подпись` — текст под роликом.

Числа в речи записаны словами и ведут в реестр: [пятьдесят три](c:rli-dec), число из новости — [две](n:10278),
из раздела самого отчёта — [пяти](#science). Знак после имени числа значит «округлено с запасом»:
[треть](c:gdp-ratio+) — сказали не меньше, чем есть, [четверти](c:gdp-ratio-) — не больше.
Проверяет quarterly.py check, готовые тексты кладёт рядом со страницей quarterly.py build --apply.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import quarterly as Q

LINK = re.compile(r"\[([^\]]+)\]\(((?:c:|n:|#)[^)\s]+)\)")
WORD = re.compile(r"[а-яёa-z\d-]+", re.I)


@dataclass
class Reel:
    """Один ролик. body — абзацы: (где звучит, текст); где — "" всегда, «ролик» или «речь»."""
    key: str
    title: str
    body: list[tuple[str, str]] = field(default_factory=list)
    titles: list[tuple[str, str]] = field(default_factory=list)
    post: str = ""

    def text(self, alone: bool) -> str:
        """Что звучит: alone — ролик отдельно, иначе та же часть внутри полной речи."""
        return "\n\n".join(t for where, t in self.body if where in ("", "ролик" if alone else "речь"))


def load(q: str) -> list[Reel]:
    """Ролики выпуска по порядку. Пусто, если речи у выпуска нет."""
    path = Q.QROOT / q / "voice.ru.md"
    if not path.exists():
        return []
    out = []
    parts = re.split(r"^## (.*?)\s*\{#(reel\d+)\}\s*$", path.read_text(encoding="utf-8"), flags=re.M)
    for title, key, src in zip(parts[1::3], parts[2::3], parts[3::3]):
        src = re.split(r"^## ", src, flags=re.M)[0]
        chunk = {"": "", **dict(zip(*[iter(re.split(r"^### (.*?)\s*$", src, flags=re.M)[1:])] * 2))}
        chunk[""] = re.split(r"^### ", src, flags=re.M)[0]
        reel = Reel(key, re.sub(r"^\d+\.\s*", "", title))
        for p in filter(None, (x.strip() for x in chunk[""].split("\n\n"))):
            m = re.match(r">\s*(ролик|речь):\s*", p)
            reel.body.append((m.group(1), p[m.end():]) if m else ("", p))
        for line in chunk.get("Титры", "").splitlines():
            if line.startswith("- ") and "|" in line:
                cue, _, caption = line[2:].partition("|")
                reel.titles.append((cue.strip(), caption.strip()))
        reel.post = chunk.get("Подпись", "").strip()
        out.append(reel)
    return out


def plain(text: str) -> str:
    return LINK.sub(r"\1", text)


def speech(reels: list[Reel]) -> str:
    """Вся речь подряд, с переходами между частями."""
    return "\n\n".join(r.text(alone=False) for r in reels)


def claim_ids(text: str) -> set[str]:
    """Имена чисел из реестра, на которые ссылается текст речи или постов."""
    return {c.rstrip("+-") for _, ref in LINK.findall(text) if ref.startswith("c:") for c in ref[2:].split("/")}


def script(reels: list[Reel], notes: list[tuple[str, str]]) -> str:
    """Лист для монтажа: текст роликов с надписями на своих местах, подписи, произношение имён и советы."""
    out = []
    for n, r in enumerate(reels, 1):
        text, at = plain(r.text(alone=True)), 0
        for cue, caption in r.titles:
            found = text.find(cue, at)
            if found >= 0:
                mark = f"[титр: {plain(caption)}] "
                text, at = text[:found] + mark + text[found:], found + len(mark) + len(cue)
        out.append(f"РОЛИК {n}. {r.title.upper()}\n\n{text}\n\nПодпись под роликом:\n{plain(r.post)}")
    return "\n\n\n".join(out + [f"{title.upper()}\n\n{body.strip()}" for title, body in notes]) + "\n"


def files(q: str) -> dict[str, str]:
    """Тексты для озвучки, которые ложатся рядом со страницей."""
    reels = load(q)
    if not reels:
        return {}
    src = (Q.QROOT / q / "voice.ru.md").read_text(encoding="utf-8")
    notes = re.findall(r"^## ([^\n]*?)\s*\{#(?!reel)\w+\}\s*\n(.*?)(?=^## |\Z)", src, re.S | re.M)
    return {"voiceover.txt": plain(speech(reels)) + "\n",
            **{f"voiceover.{n}.txt": plain(r.text(alone=True)) + "\n" for n, r in enumerate(reels, 1)},
            "voiceover.full.txt": script(reels, notes)}


# ── числа словами ────────────────────────────────────────────────────────────

def _numerals() -> dict[str, float]:
    out = {}
    def add(n: float, forms: str) -> None:
        out.update({f: n for f in forms.split()})
    add(1, "один одна одно одну одного одной одним одном")
    add(1.5, "полтора полторы полутора")
    add(2, "два две двух двум двумя")
    add(3, "три трёх трех трём трем тремя")
    add(4, "четыре четырёх четырех четырём четырем четырьмя")
    add(8, "восемь восьми восемью восьмью")
    add(40, "сорок сорока")
    add(90, "девяносто девяноста")
    add(100, "сто ста")
    for n, stem in ((5, "пят"), (6, "шест"), (7, "сем"), (9, "девят"), (10, "десят"), (20, "двадцат"), (30, "тридцат")):
        add(n, f"{stem}ь {stem}и {stem}ью")
    for n, stem in enumerate("один две три четыр пят шест сем восем девят".split(), 11):
        add(n, f"{stem}надцать {stem}надцати {stem}надцатью")
    for n, a, b in ((50, "пять", "пяти"), (60, "шесть", "шести"), (70, "семь", "семи"), (80, "восемь", "восьми")):
        add(n, f"{a}десят {b}десяти {a}юдесятью")
    for n, forms in ((200, "двести двухсот"), (300, "триста трёхсот"), (400, "четыреста четырёхсот"), (500, "пятьсот пятисот"),
                     (600, "шестьсот шестисот"), (700, "семьсот семисот"), (800, "восемьсот восьмисот"), (900, "девятьсот девятисот")):
        add(n, forms)
    return out


NUMERALS = _numerals()
SCALES = {"тысяч": 1e3, "миллион": 1e6, "миллиард": 1e9, "триллион": 1e12}
SHARES = {w: v for v, forms in ((1 / 2, "половина половины половину половине"), (1 / 3, "треть трети"), (1 / 4, "четверть четверти"))
          for w in forms.split()}
TIMES = {"вдвое": 2, "втрое": 3, "вчетверо": 4, "впятеро": 5}
ORDINALS = {"втор": 2, "трет": 3, "четверт": 4, "четвёрт": 4, "пят": 5, "шест": 6, "седьм": 7, "восьм": 8, "девят": 9, "десят": 10}


def spoken(text: str) -> list[float]:
    """Числа, записанные словами: «восемьдесят пять тысяч» → 85000, «пятая часть» → 0.2, «доллар пятнадцать» → 1.15.

    Отдельное «один» числом не считается: в речи это чаще «какой-то» или «некий».
    """
    words, out, i = WORD.findall(text.lower()), [], 0
    while i < len(words):
        w, start = words[i], i
        after = words[i + 1] if i + 1 < len(words) else ""
        nth = next((v for k, v in ORDINALS.items() if (after if w.startswith("кажд") else w).startswith(k)), 0)
        if nth and (w.startswith("кажд") or w not in NUMERALS and after.startswith("част")):
            out.append(1 / nth)
            i += 2
            continue
        if w in TIMES:
            out.append(TIMES[w])
        elif w in SHARES:
            out.append(SHARES[w])
        elif w.startswith("доллар") and NUMERALS.get(after, 100) < 100:
            out.append(1 + NUMERALS[after] / 100)
            i += 2
            continue
        elif w in NUMERALS or any(w.startswith(k) for k in SCALES):
            total, cur = 0.0, 0.0
            while i < len(words):
                w = words[i]
                scale = next((v for k, v in SCALES.items() if w.startswith(k)), 0)
                if w in NUMERALS:
                    cur += NUMERALS[w]
                elif scale:
                    total, cur = total + (cur or 1) * scale, 0.0
                elif words[i:i + 2] == ["с", "половиной"]:
                    cur, i = cur + 0.5, i + 1
                else:
                    break
                i += 1
            if (i - start > 1) or words[start] in NUMERALS and NUMERALS[words[start]] != 1:
                out.append(total + cur)
            continue
        elif "-" in w and all(p in NUMERALS for p in w.split("-")):  # «три-четыре»
            out += [NUMERALS[p] for p in w.split("-")]
        i += 1
    return out


def written(text: str) -> list[float]:
    """Числа, записанные цифрами: «45 394», «$0,76», «около 100 миллионов»."""
    out = []
    for m in re.finditer(r"(\d[\d\u00a0\u202f ]*(?:[.,]\d+)?)\s*(тыс|млн|миллион|млрд|миллиард|трлн)?", text):
        scale = {"тыс": 1e3, "млн": 1e6, "миллион": 1e6, "млрд": 1e9, "миллиард": 1e9, "трлн": 1e12}.get(m.group(2), 1)
        out.append(float(re.sub(r"[\s\u00a0\u202f]", "", m.group(1)).replace(",", ".")) * scale)
    return out


def agrees(said: float, real: float, words: str, bound: str = "") -> bool:
    """Сказанное равно записанному с точностью до округления на слух.

    Проценты бывают долями, доллары центами, индекс — «на двенадцать процентов меньше».
    Минуты называют часами. После «больше» и «почти» число можно округлить сильнее, до 15%, но только в эту сторону.
    bound «+» — сказали с запасом вверх («хотя бы треть» при пороге 27%), «-» — с запасом вниз.
    """
    forms = [real, real / 100, real * 100] + ([real / 60] if re.search(r"\bчас", words) else [])
    forms += [100 - real] if re.search("меньше|fewer|−", words) and real < 100 else []
    forms += [real - 100] if re.search(r"больше|more|\+", words) and 100 < real < 200 else []
    if bound:
        low, high = (1, 1.35) if bound == "+" else (0.75, 1)
        return any(low * x <= said <= high * x for x in forms if x)
    more, almost = "больше" in words, "почти" in words
    return any(abs(said - x) <= 0.03 * x or more and 0.85 * x <= said <= x or almost and x <= said <= 1.15 * x for x in forms if x)


def expected(ref: str, claims: dict, q: str) -> list[float]:
    """Какие числа стоят за ссылкой: из реестра, из новости или из раздела отчёта."""
    if ref.startswith("c:"):
        ids = [c.rstrip("+-") for c in ref[2:].split("/")]
        vals = [claims.get(c, {}).get("value") for c in ids]
        if len(ids) == 2:
            return [vals[0] / vals[1]] if all(vals) else []
        show = claims.get(ids[0], {}).get("show_ru", "")
        return ([vals[0]] if isinstance(vals[0], (int, float)) else []) + written(show) + spoken(show)
    if ref.startswith("n:"):
        slug = next((s for s, (n, _) in Q.news_numbers().items() if n == int(ref[2:])), "")
        page = Q.NEWS / slug / "index.html"
        text = Q.page_text(page.read_text(encoding="utf-8")) if slug and page.exists() else ""
    else:
        body = Q.load_report(q, "ru")[1]
        m = re.search(r"^#+ (.*)\{" + re.escape(ref) + r"\}(.*?)(?=^## |\Z)", body, re.S | re.M)
        text = Q.visible_text(m.group(1) + m.group(2)) if m else ""
        if ref == "#forecasts":
            text = " ".join(f["ru"] for f in Q.read_json(Q.QROOT / q / "forecasts.json")["forecasts"])
    return written(text) + spoken(text)


def wrong_numbers(body: str, claims: dict, q: str, read=spoken) -> list[str]:
    """Числа, которые не сошлись с источником. read — как число записано: словами (речь) или цифрами (титры, посты)."""
    out = []
    for m in LINK.finditer(body):
        ref, said = m.group(2), read(m.group(1))
        if ref.startswith("c:") and not claim_ids(m.group(0)) <= set(claims):
            out.append(f"нет в реестре: {ref}")
            continue
        before = WORD.findall(plain(body[max(0, m.start() - 60):m.start()]).lower())[-3:]
        after = WORD.findall(plain(body[m.end():m.end() + 60]).lower())[:2]
        around = " ".join([*before, m.group(1).lower(), *after])
        bound = ref[-1] if ref[-1] in "+-" else ""
        real = expected(ref, claims, q) if said else []
        if not all(any(agrees(v, r, around, bound) for r in real) for v in said):
            out.append(f"«{m.group(1)}» ({ref})")
    return out


# ── проверка ─────────────────────────────────────────────────────────────────

def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]


def check(q: str, rules: dict, claims: dict, out) -> None:
    lim, reels = rules["listener"], load(q)
    out.add(len(reels) == lim["reels"], f"речь: нарезана на {lim['reels']} роликов", ", ".join(r.title for r in reels) or "нет voice.ru.md")
    if not reels:
        return
    alone, whole = [plain(r.text(alone=True)) for r in reels], plain(speech(reels))
    names = [str(n) for n in range(1, len(reels) + 1)]

    # длина
    sec, (a, b) = [len(t) / lim["chars_per_second"] for t in alone], lim["reel_seconds"]
    clock = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    out.add(all(a <= s <= b for s in sec), f"речь: каждый ролик от {clock(a)} до {clock(b)}", ", ".join(map(clock, sec)))
    total = len(whole) / lim["chars_per_second"]
    out.add(total <= lim["total_seconds"], f"речь: вся вместе не дольше {clock(lim['total_seconds'])}", f"{clock(total)}, {len(whole)} знаков")

    # как начинается, звучит и заканчивается
    count = lambda t: len(WORD.findall(t))
    first, hook = [count(sentences(t)[0]) for t in alone], [count(t.split("\n\n")[0]) for t in alone]
    out.add(max(first) <= lim["first_sentence_words"] and max(hook) <= lim["hook_words"],
            f"речь: первая фраза до {lim['first_sentence_words']} слов, завязка до {lim['hook_words']}", f"{first} и {hook}")
    calls = [" ".join(t for where, t in r.body if where == "ролик") for r in reels]
    out.add(all(0 < count(c) <= lim["call_words"] for c in calls), f"речь: ролик заканчивается обращением к зрителю до {lim['call_words']} слов",
            ", ".join(str(count(c)) for c in calls))
    words = [[count(s) for s in sentences(t)] for t in (*alone, whole)]
    longest, mean = max(map(max, words)), max(sum(w) / len(w) for w in words)
    out.add(longest <= lim["sentence_words"] and mean <= lim["sentence_words_mean"],
            f"речь: предложения до {lim['sentence_words']} слов, в среднем до {lim['sentence_words_mean']}", f"{longest} и {mean:.1f}")
    lost = [f"{n}: {who}" for n, t in zip(names, alone) for who, why in lim["explain"].items() if who in t and not re.search(why, t, re.I)]
    out.add(not lost, "речь: каждый ролик понятен без остальных, имена в нём объяснены", "; ".join(lost))

    # числа
    body = "\n\n".join(t for r in reels for _, t in r.body)
    wrong = wrong_numbers(body, claims, q)
    out.add(not wrong, "речь: числа словами равны числам в источниках", "; ".join(wrong[:6]) or f"{len(LINK.findall(body))} ссылок")
    dense, amount = [], []
    for r in reels:
        found = [(s, sum(len(spoken(t)) for t, _ in LINK.findall(s))) for s in sentences(r.text(alone=True))]
        amount.append(sum(n for _, n in found))
        dense += [plain(s)[:60] for s, n in found if n > lim["numbers_per_sentence"]]
    out.add(max(amount) <= lim["numbers_per_reel"] and not dense,
            f"речь: чисел в ролике не больше {lim['numbers_per_reel']}, в предложении не больше {lim['numbers_per_sentence']}",
            "; ".join(dense[:3]) or ", ".join(map(str, amount)))
    rest = LINK.sub("—", body)
    for pattern in lim["free_numbers"]:
        rest = re.sub(pattern, "—", rest, flags=re.I)
    loose = [s[:70] for s in sentences(rest) if spoken(s)]
    out.add(not loose, "речь: нет чисел без источника", "; ".join(loose[:5]))

    # язык
    said = plain(body)
    hits = [f"{name}: «{m.group(0)}»" for name, pat in {**lim["banned"], **rules["style_ru"]}.items()
            for m in re.finditer(pat, said, 0 if name in lim["banned"] else re.I)]
    out.add(not hits, "речь: читается вслух без запинок, правила редактора", "; ".join(hits[:6]))

    # титры и подписи
    bad = []
    for n, r, t in zip(names, reels, alone):
        lo, hi = lim["titles"]
        if not lo <= len(r.titles) <= hi:
            bad.append(f"{n}: надписей {len(r.titles)}")
        at = 0
        for cue, caption in r.titles:
            found = t.find(cue, at)
            bad += [f"{n}: в тексте нет слов «{cue}»"] if found < 0 else []
            at = max(at, found)
            bad += [f"{n}: длинная надпись «{plain(caption)}»"] if len(plain(caption)) > lim["title_chars"] else []
            free = LINK.sub("", caption)
            for pattern in lim["free_title_numbers"]:
                free = re.sub(pattern, "", free)
            bad += [f"{n}: число без источника «{plain(caption)}»"] if re.search(r"\d", free) else []
            bad += [f"{n}: {w}" for w in wrong_numbers(caption, claims, q, written)]
    out.add(not bad, f"речь: у ролика {lim['titles'][0]}–{lim['titles'][1]} надписей до {lim['title_chars']} знаков, каждая на своём месте",
            "; ".join(bad[:5]) or ", ".join(str(len(r.titles)) for r in reels))
    bad = []
    for n, r in zip(names, reels):
        text = plain(r.post)
        bad += [f"{n}: {len(text)} знаков"] if not 0 < len(text) <= lim["post_chars"] else []
        heard = spoken(plain(r.text(alone=True))) + [1e6]
        bad += [f"{n}: «{v:g}» не звучит в ролике" for v in written(text) if not any(abs(v - h) <= 0.03 * h for h in heard)]
        bad += [f"{n}: {name} «{m.group(0)}»" for name, pat in rules["style_ru"].items() for m in re.finditer(pat, text, re.I)]
    out.add(not bad, f"речь: подпись под роликом до {lim['post_chars']} знаков, числа те же, что в ролике",
            "; ".join(bad[:5]) or ", ".join(str(len(plain(r.post))) for r in reels))
