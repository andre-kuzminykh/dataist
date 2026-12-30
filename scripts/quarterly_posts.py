"""Посты к квартальному отчёту: Telegram, LinkedIn и X.

Источник — quarterly/<квартал>/posts.md: раздел на каждую площадку, числа ведут в реестр, {url} — адрес страницы.
Проверяет quarterly.py check, готовые тексты кладёт рядом со страницей quarterly.py build --apply.
"""
from __future__ import annotations

import re

import quarterly as Q
import quarterly_voice as V

FILES = {"telegram": "post.telegram.txt", "linkedin-ru": "post.linkedin.ru.txt", "linkedin-en": "post.linkedin.en.txt",
         "x-ru": "post.x.ru.txt", "x-en": "post.x.en.txt"}
URL = re.compile(r"https?://\S+")


def lang(key: str) -> str:
    return "en" if key.endswith("-en") else "ru"


def load(q: str) -> dict[str, str]:
    """Разделы файла по площадкам, со ссылками на реестр. Пусто, если постов у выпуска нет."""
    path = Q.QROOT / q / "posts.md"
    if not path.exists():
        return {}
    parts = re.split(r"^## .*?\{#([\w-]+)\}\s*$", path.read_text(encoding="utf-8"), flags=re.M)
    return {k: v.strip() for k, v in zip(parts[1::2], parts[2::2]) if k in FILES}


def ready(text: str, url: str) -> str:
    """Пост, каким его увидит читатель."""
    return V.plain(text).replace("{url}", url)


def files(q: str, urls: dict[str, str]) -> dict[str, str]:
    return {FILES[k]: ready(v, urls[lang(k)]) + "\n" for k, v in load(q).items()}


def thread(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"^---$", text, flags=re.M)]


def weight(text: str) -> int:
    """Длина поста так, как её считает X: ссылка — 23, латиница и кириллица — 1, эмодзи и стрелки — 2."""
    light = lambda c: c <= 0x10FF or 0x2000 <= c <= 0x200D or 0x2010 <= c <= 0x201F or 0x2032 <= c <= 0x2037
    return 23 * len(URL.findall(text)) + sum(1 if light(ord(ch)) else 2 for ch in URL.sub("", text))


def check(q: str, rules: dict, claims: dict, urls: dict[str, str], out) -> None:
    lim, posts = rules["posts"], load(q)
    out.add(set(posts) == set(FILES), "посты: Telegram, LinkedIn и X, последние два на двух языках", ", ".join(posts) or "нет posts.md")
    text = {k: ready(v, urls[lang(k)]) for k, v in posts.items()}
    numbers = {k: sum(bool(re.search(r"\d", t)) for t, _ in V.LINK.findall(v)) for k, v in posts.items()}

    for k, name in (("telegram", "Telegram"), ("linkedin-ru", "LinkedIn RU"), ("linkedin-en", "LinkedIn EN")):
        if k not in text:
            continue
        rule, t = lim[k.split("-")[0]], text[k]
        (a, b), paras = rule["chars"], t.split("\n\n")
        bad = [] if a <= len(t) <= b else [f"{len(t)} знаков"]
        head = paras[0]
        most = rule.get("first_line") or rule["fold"]  # в LinkedIn до кнопки «ещё» видно около 210 знаков
        bad += [f"начало {len(head)} знаков"] if len(head) > most else []
        bad += [f"чисел {numbers[k]}"] if numbers[k] > rule["numbers"] else []
        bad += ["в конце нет вопроса"] if not paras[-1].endswith("?") else []
        bad += [f"ссылок {len(URL.findall(t))}"] if len(URL.findall(t)) != 1 else []
        bad += [f"длинный абзац «{p[:40]}…»" for p in paras if len(p) > lim["paragraph_chars"]]
        out.add(not bad, f"посты: {name} — {a}–{b} знаков, начало до {most}, чисел до {rule['numbers']}, вопрос в конце",
                "; ".join(bad) or f"{len(t)} знаков, начало {len(head)}, чисел {numbers[k]}")
    for k, name in (("x-ru", "X RU"), ("x-en", "X EN")):
        if k not in text:
            continue
        rule, chain = lim["x"], thread(text[k])
        (a, b), sizes = rule["posts"], [weight(p) for p in chain]
        bad = [] if a <= len(chain) <= b else [f"постов {len(chain)}"]
        bad += [f"пост {n}: {s} знаков" for n, s in enumerate(sizes, 1) if s > rule["chars"]]
        bad += ["ссылка не только в последнем посте"] if [bool(URL.search(p)) for p in chain] != [False] * (len(chain) - 1) + [True] else []
        bad += [f"чисел {numbers[k]}"] if numbers[k] > rule["numbers"] else []
        out.add(not bad, f"посты: {name} — цепочка из {a}–{b} постов до {rule['chars']} знаков, ссылка в последнем",
                "; ".join(bad) or ", ".join(map(str, sizes)))

    wrong, loose, hits = [], [], []
    for k, src in posts.items():
        wrong += [f"{k}: {w}" for w in V.wrong_numbers(src, claims, q, V.written)]
        rest = V.LINK.sub(" ", src)
        for pattern in rules["free_numbers"] + lim["free_numbers"]:
            rest = re.sub(pattern, " ", rest)
        loose += [f"{k}: …{rest[max(0, m.start() - 25):m.end() + 12]}…".replace("\n", " ") for m in re.finditer(r"\d+", rest)]
        style = rules["style_en" if lang(k) == "en" else "style_ru"]
        hits += [f"{k}: {name} «{m.group(0)[:30]}»" for name, pat in {**lim["banned"], **style}.items()
                 for m in re.finditer(pat, "\n\n".join(thread(text[k])), re.I)]
    out.add(not wrong and not loose, "посты: числа равны реестру, чисел без источника нет", "; ".join((wrong + loose)[:6]))
    out.add(not hits, "посты: без хэштегов, маркеров и машинных оборотов, правила редактора", "; ".join(hits[:6]))
    if {"x-ru", "x-en", "linkedin-ru", "linkedin-en"} <= set(posts):
        same = all(V.claim_ids(posts[a]) == V.claim_ids(posts[b]) for a, b in (("x-ru", "x-en"), ("linkedin-ru", "linkedin-en")))
        out.add(same, "посты: на русском и английском одни и те же числа")
