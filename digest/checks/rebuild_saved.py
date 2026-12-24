#!/usr/bin/env python3
"""Пересобрать выпуск № 1 (27.11.2026), когда YouTube и Telegram закрыты.

Нужен, чтобы увидеть правку вёрстки, не дожидаясь доступа к сети: содержание выпуска всегда одно и то же.
Видео и посты берутся из issue-1.json, их картинки — из digest/preview/ru/img, новости и английские разделы — из файлов сайта.
    python3 digest/checks/rebuild_saved.py ru digest/preview/ru
    python3 digest/checks/rebuild_saved.py en digest/preview/en
"""
import datetime as dt
import inspect
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = HERE.parent
IMAGES = DIGEST / "preview" / "ru" / "img"
ISSUE = dt.date(2026, 11, 27)

if __name__ == "__main__":
    lang, out = sys.argv[1], Path(sys.argv[2])
    sys.path.insert(0, str(DIGEST))
    import build

    build.FIRST_ISSUE = ISSUE                 # сохранённый выпуск остаётся № 1, даже когда в сборке поменяют дату первого номера
    saved = json.loads((HERE / "issue-1.json").read_text("utf-8"))
    dated = lambda items: [dict(x, date=dt.date.fromisoformat(x["date"])) for x in items]
    clean = getattr(build, "video_title", lambda s: s)
    build.youtube = lambda lang: [dict(v, title=clean(v["title"])) for v in dated(saved["videos"])] if lang == "ru" else []
    build.telegram = lambda channel: dated(saved["channels"][channel])

    (out / "img").mkdir(parents=True, exist_ok=True)
    if (out / "img").resolve() != IMAGES and lang == "ru":
        for f in IMAGES.glob("*"):
            shutil.copy(f, out / "img" / f.name)

    url = f"https://dataist.ai/digest/preview/{lang}/"
    extra = {"sent_file": out / "sent.json"} if "sent_file" in inspect.signature(build.build).parameters else {}
    meta = build.build(lang, ISSUE, out, fill=True, web_url=url, unsub_url="#", base_url=url, archive=DIGEST / "issues.json", **extra)[1]
    print("тема:     ", meta["subject"])
    print("под темой:", meta["preheader"])
