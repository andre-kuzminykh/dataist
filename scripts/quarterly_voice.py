"""Речь для озвучки квартального отчёта: тексты для диктора и проверка на слух.

Источник — quarterly/<квартал>/voice.ru.md: полная речь для аудио и короткая для вертикального видео.
Числа в ней записаны словами и ведут в реестр: [пятьдесят три](c:rli-dec), во сколько раз — [вдвое](c:это/к этому),
число из новости — [двух статей](n:10278), из раздела самого отчёта — [пяти](#science).
Проверяет quarterly.py check, готовые тексты кладёт рядом со страницей quarterly.py build --apply.
"""
from __future__ import annotations

import re

import quarterly as Q

FILES = {"short": "voiceover.txt", "full": "voiceover.full.txt"}  # voiceover.txt — так же, как у статей сайта
LINK = re.compile(r"\[([^\]]+)\]\(((?:c:|n:|#)[^)\s]+)\)")
WORD = re.compile(r"[а-яёa-z\d-]+", re.I)


def load(q: str) -> dict[str, str]:
    """Речь по разделам файла: {"full": …, "short": …}. Пусто, если речи у выпуска нет."""
    path = Q.QROOT / q / "voice.ru.md"
    if not path.exists():
        return {}
    parts = re.split(r"^## .*?\{#([\w-]+)\}\s*$", path.read_text(encoding="utf-8"), flags=re.M)
    return {k: v.strip() for k, v in zip(parts[1::2], parts[2::2]) if k in FILES}


def plain(text: str) -> str:
    return LINK.sub(r"\1", text)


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
    """Числа, записанные словами: «восемьдесят пять тысяч» → 85000, «каждая пятая» → 0.2, «доллар пятнадцать» → 1.15.

    Отдельное «один» числом не считается: в речи это чаще «какой-то» или «некий».
    """
    words, out, i = WORD.findall(text.lower()), [], 0
    while i < len(words):
        w, start = words[i], i
        after = words[i + 1] if i + 1 < len(words) else ""
        if w.startswith("кажд") and (n := next((v for k, v in ORDINALS.items() if after.startswith(k)), 0)):
            out.append(1 / n)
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
        i += 1
    return out


def written(text: str) -> list[float]:
    """Числа, записанные цифрами: «45 394», «$0,76», «около 100 миллионов»."""
    out = []
    for m in re.finditer(r"(\d[\d\u00a0\u202f ]*(?:[.,]\d+)?)\s*(тыс|млн|миллион|млрд|миллиард|трлн)?", text):
        scale = {"тыс": 1e3, "млн": 1e6, "миллион": 1e6, "млрд": 1e9, "миллиард": 1e9, "трлн": 1e12}.get(m.group(2), 1)
        out.append(float(re.sub(r"[\s\u00a0\u202f]", "", m.group(1)).replace(",", ".")) * scale)
    return out


def agrees(said: float, real: float, words: str) -> bool:
    """Сказанное равно записанному с точностью до округления на слух.

    Проценты бывают долями, доллары центами, индекс — «на двенадцать процентов меньше».
    После «больше» и «почти» число можно округлить сильнее, но только в эту сторону.
    """
    forms = [real, real / 100, real * 100] + ([100 - real] if "меньше" in words and real < 100 else [])
    more, almost = "больше" in words, "почти" in words
    return any(abs(said - x) <= 0.03 * x or more and 0.85 * x <= said <= x or almost and x <= said <= 1.1 * x for x in forms if x)


def expected(ref: str, claims: dict, q: str) -> list[float]:
    """Какие числа стоят за ссылкой: из реестра, из новости или из раздела отчёта."""
    if ref.startswith("c:"):
        ids = ref[2:].split("/")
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


# ── проверка ─────────────────────────────────────────────────────────────────

def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]


def check(q: str, rules: dict, claims: dict, out) -> None:
    lim, parts = rules["listener"], load(q)
    out.add(set(parts) == set(FILES), "речь для озвучки: полная и короткая", ", ".join(parts) or "нет voice.ru.md")
    if set(parts) != set(FILES):
        return
    text = {k: plain(v) for k, v in parts.items()}
    for k, name in (("full", "полная"), ("short", "короткая")):
        sec, (a, b) = len(text[k]) / lim["chars_per_second"], lim[k + "_seconds"]
        out.add(a <= sec <= b, f"речь: {name} звучит {a}–{b} секунд", f"{sec:.0f} с, {len(text[k])} знаков")
    words = {k: [len(WORD.findall(s)) for s in sentences(v)] for k, v in text.items()}
    longest, mean = max(max(w) for w in words.values()), max(sum(w) / len(w) for w in words.values())
    out.add(longest <= lim["sentence_words"] and mean <= lim["sentence_words_mean"],
            f"речь: предложения до {lim['sentence_words']} слов, в среднем до {lim['sentence_words_mean']}", f"{longest} и {mean:.1f}")
    hook = max(len(WORD.findall(t.split("\n\n")[0])) for t in text.values())
    out.add(hook <= lim["hook_words"], f"речь: начинается с образа не длиннее {lim['hook_words']} слов", f"{hook}")

    wrong, count, dense = [], {}, []
    for k, body in parts.items():
        count[k] = 0
        for s in sentences(body):
            here = [n for t, _ in LINK.findall(s) for n in spoken(t)]
            count[k] += len(here)
            if len(here) > lim["numbers_per_sentence"]:
                dense.append(plain(s)[:60])
        for m in LINK.finditer(body):
            said, real = spoken(m.group(1)), expected(m.group(2), claims, q)
            around = " ".join(WORD.findall(plain(body[max(0, m.start() - 60):m.start()]).lower())[-3:] + [m.group(1).lower()]
                              + WORD.findall(plain(body[m.end():m.end() + 60]).lower())[:2])
            if m.group(2).startswith("c:") and not set(m.group(2)[2:].split("/")) <= set(claims) \
                    or not all(any(agrees(v, r, around) for r in real) for v in said):
                wrong.append(f"«{m.group(1)}» ({m.group(2)})")
    out.add(not wrong, "речь: числа словами равны числам в источниках", "; ".join(wrong[:5]) or f"{sum(count.values())}")
    out.add(count["full"] <= lim["numbers"] and not dense,
            f"речь: чисел не больше {lim['numbers']}, в предложении не больше {lim['numbers_per_sentence']}", "; ".join(dense[:3]) or f"{count['full']}")
    loose = []
    for body in parts.values():
        rest = LINK.sub("—", body)
        for pattern in lim["free_numbers"]:
            rest = re.sub(pattern, "—", rest, flags=re.I)
        loose += [s[:60] for s in sentences(rest) if spoken(s)]
    out.add(not loose, "речь: нет чисел без источника", "; ".join(loose[:4]))
    both = "\n".join(text.values())
    hits = [f"{name}: «{m.group(0)}»" for name, pat in {**lim["banned"], **rules["style_ru"]}.items()
            for m in re.finditer(pat, both, 0 if name in lim["banned"] else re.I)]
    out.add(not hits, "речь: читается вслух без запинок, правила редактора", "; ".join(hits[:6]))
