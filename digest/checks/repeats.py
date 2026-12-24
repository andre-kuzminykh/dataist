#!/usr/bin/env python3
"""Проверка на повторы: английский выпуск собирается подряд за несколько пятниц на настоящих данных сайта.

    python3 digest/checks/repeats.py              # пятницы 27.11–18.12.2026
    python3 digest/checks/repeats.py 2027-01-15 3 # с какой пятницы и сколько выпусков
Русский выпуск так не проверить: его видео и посты берутся из YouTube и Telegram, но отбор материалов у него тот же.
Каждый выпуск видит только то, что вышло к его пятнице. Ничего в репозитории не меняет.
"""
import datetime as dt
import html
import inspect
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build  # noqa: E402

first = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date(2026, 11, 27)
days = [first + dt.timedelta(days=7 * i) for i in range(int(sys.argv[2]) if len(sys.argv) > 2 else 4)]
journal = "sent_file" in inspect.signature(build.build).parameters        # есть ли в сборке журнал отправленного
build.youtube = lambda lang: []
build.save_cover = lambda *a, **k: None                                   # картинки здесь не нужны
if hasattr(build, "cover_art"):
    build.cover_art.make = lambda jobs, **k: None
research, author, now = build.research, build.author_en, [None]
build.research = lambda lang: [x for x in research(lang) if x["date"] <= now[0]]
build.author_en = lambda: [x for x in author() if x["date"] <= now[0]]

seen, repeats, rows = {}, 0, []
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "issues.json").write_text("{}", "utf-8")
    for k, day in enumerate(days):
        now[0], out = day, tmp / day.isoformat()
        url = f"https://dataist.ai/digest/{day}/en/"
        kw = {"sent_file": tmp / "sent.json"} if journal else {}
        # без журнала недостающее добирается только через --fill, с журналом --fill нужен лишь первому выпуску
        build.build("en", day, out, fill=k == 0 or not journal, web_url=url, unsub_url="#", base_url=url, archive=tmp / "issues.json", record=True, **kw)
        mail, line = (out / "email.html").read_text("utf-8"), []
        for part in re.split(r"(?=\d\d — [^<]+</td>)", mail)[1:]:
            name = re.match(r"\d\d — ([^<]+)<", part).group(1)
            urls = {html.unescape(a or b) for a, b in re.findall(r'<h2 class="h1"[^>]*><a href="([^"]+)"|<a class="tn-t" href="([^"]+)"', part)}
            again = len(urls & seen.setdefault(name, set()))
            seen[name] |= urls
            repeats += again
            line.append(f"{name} {len(urls)}" + (f" (повторов {again})" if again else ""))
        rows.append(f"{day:%d.%m.%Y}: " + ", ".join(line))
print("\n".join(rows))
print(f"{'✗' if repeats else '✓'} повторов за {len(days)} выпуска: {repeats}")
sys.exit(1 if repeats else 0)
