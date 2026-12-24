#!/usr/bin/env python3
"""Страница для владельца: свежий номер (письмо и газета), «было / стало», анимации разделов, стена обложек.

Сайт пока не выложен, поэтому показать письмо можно только так: собрать папку и отдать её целиком в артефакт
«Письмо с обложкой» (инструмент publish_files). Всё лежит рядом, наружу ведут только ссылки.
    python3 digest/page/make.py /tmp/page /tmp/issue      # /tmp/issue/{ru,en} — папки, собранные build.py с --preview
    python3 digest/page/make.py /tmp/page                 # без второй папки — выпуск № 1 из digest/preview
Картинки названы по содержимому: при обновлении артефакта отправлять нужно только имена, которых в нём ещё нет, и страницы.
Нужны Pillow, numpy, Node и Playwright с Chromium.
"""
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PREVIEW = ROOT / "digest" / "preview"
SITE_FILE = re.compile(r'https://dataist\.ai/[^"\'\s)<>]*\.(?:jpe?g|png|gif|mp4|webp)')
sys.path.insert(0, str(HERE.parent))


def base_of(letter):
    """Адрес папки, под которым собран выпуск: digest/2026-12-25/ru."""
    m = re.search(r"https://dataist\.ai/([^\"'\s]*?)/img/", letter)
    return m[1] if m else ""


class Page:
    def __init__(self, out):
        self.out = Path(out)

    def put(self, path, to="m"):
        """Файл → m/<начало sha256>.ext: одинаковые файлы хранятся один раз, имя меняется только вместе с содержимым."""
        name = f"{to}/{hashlib.sha256(path.read_bytes()).hexdigest()[:10]}{path.suffix}"
        (self.out / to).mkdir(parents=True, exist_ok=True)
        if not (self.out / name).exists():
            shutil.copyfile(path, self.out / name)
        return name

    def pack(self, text, folder, to, inner):
        """Письмо или газета → папка to: картинки рядом, ссылки в новой вкладке, переходы в газету остаются внутри показа."""
        lost, base = [], base_of(text)

        def sub(m):
            u = html.unescape(m.group(0)).replace("https://dataist.ai/", "")
            path = folder / u if u.startswith("img/") else folder / u[len(base) + 1:] if base and u.startswith(base + "/") else ROOT / u
            if not path.exists():
                lost.append(str(path))
                return m.group(0)
            return "../" + self.put(path)
        text = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\s*|<meta property="og:[^>]*>\s*|<script type="application/ld\+json">.*?</script>', "", text, flags=re.S)
        text = re.sub(r"""(?<=["'(])img/[\w./-]+\.(?:jpg|png)""", sub, SITE_FILE.sub(sub, text))
        text = text.replace("<head>", '<head><base target="_blank">', 1)
        if 'data-id="' in text:                            # чужой плеер внутри показа не откроется: видео — на YouTube
            text = text.replace("</body>", '<script>document.addEventListener("click",function(e){if(e.target.closest("a[data-id]"))e.stopImmediatePropagation()},true)</script></body>', 1)
        for url, name in inner.items():
            text = text.replace(f'href="{url}"', f'href="../{name}/index.html" target="_self"')
        text = text.replace('href="#"', "")
        text = re.sub(r'(<td[^>]*>)(0\d — (Лаборатория|Lab|Академия))', lambda m: f'{m[1]}<a id="{"edu" if m[3] == "Академия" else "research"}"></a>{m[2]}', text)
        (self.out / to).mkdir(parents=True, exist_ok=True)
        (self.out / to / "index.html").write_text(text, "utf-8")
        print(f"{to}: {len(text) // 1024} КБ" + (f", НЕ НАШЛОСЬ: {lost[:4]}" if lost else ""))


def covers(page):
    """Обложки последних 44 разборов Лаборатории (стена 11×4) и общая картинка стены c/all.jpg. Возвращает [заголовок, файл] по порядку."""
    from PIL import Image
    import build
    import cover
    rows = sorted((x for x in json.loads((ROOT / "papers.json").read_text("utf-8")) if x["slug"].startswith("research/ru")
                   and (ROOT / x["slug"] / "cover_vertical.png").exists()), key=lambda x: x["date"], reverse=True)[:44]
    tmp = Path(tempfile.mkdtemp())
    jobs = [{"art": str(ROOT / x["slug"] / "cover_vertical.png"), "out": str(tmp / f"{i:02d}.jpg"), "issue": "", "date": "", "brand": "ДАТАИСТ",
             "title": re.sub(r"^[A-Za-z0-9][\w.\- ]{1,30}:\s+", "", build.squash(build.meta_tag(x["slug"], "og:title")))} for i, x in enumerate(rows)]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(cover.make, [jobs[k:k + 6] for k in range(0, len(jobs), 6)]))
    wall, names = Image.new("RGB", (11 * 288, 4 * 360), "#1b1240"), []
    for i, j in enumerate(jobs):
        im = Image.open(j["out"]).convert("RGB")
        im.resize((800, 1000), Image.LANCZOS).save(j["out"], "JPEG", quality=80, optimize=True, progressive=True)
        wall.paste(im.resize((288, 360), Image.LANCZOS), (i % 11 * 288, i // 11 * 360))
        names.append([j["title"], page.put(Path(j["out"]), "c")])
    wall.save(page.out / "c" / "all.jpg", "JPEG", quality=80, optimize=True, progressive=True)
    shutil.rmtree(tmp)
    print("обложек:", len(names))
    return names


SHOTS = r"""const{chromium}=require('playwright'),P=process.argv[2];(async()=>{const b=await chromium.launch();
await Promise.all(['now','new'].map(async n=>{const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2}),p=await c.newPage();
await p.goto('file://'+P+'/'+n+'/index.html',{waitUntil:'load'});await p.waitForTimeout(500);await p.screenshot({path:P+'/i/'+n+'.jpg',type:'jpeg',quality:82,clip:{x:0,y:0,width:390,height:800}})}));await b.close()})()"""

if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    issue = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else PREVIEW
    page = Page(out)
    ru, en = issue / "ru", issue / "en"
    letter = {"ru": (ru / "email.html").read_text("utf-8"), "en": (en / "email.html").read_text("utf-8")}
    old = (HERE / "old-letter.html").read_text("utf-8")       # письмо до обложки, вкладка «Прежнее»
    site = "https://dataist.ai/"
    inner = {site + base_of(letter["ru"]) + "/": "gaz", site + base_of(letter["en"]) + "/": "gaz-en", site + base_of(old) + "/": "gaz"}
    page.pack(letter["ru"], ru, "new", inner)
    page.pack(old, PREVIEW / "ru", "now", inner)
    page.pack(letter["en"], en, "en", inner)
    page.pack((ru / "index.html").read_text("utf-8"), ru, "gaz", inner)
    page.pack((en / "index.html").read_text("utf-8"), en, "gaz-en", inner)
    (out / "i").mkdir(exist_ok=True)
    for name, src in (("ad-wide", "ait-explainer-ru"), ("ad-tall", "ait-vertical-ru")):
        shutil.copyfile(ROOT / "digest" / "assets" / f"{src}.gif", out / "i" / f"{name}.gif")
    subprocess.run(["node", "-e", SHOTS.replace("process.argv[2]", "process.argv[1]"), str(out)], check=True, timeout=60)
    text = (HERE / "index.html").read_text("utf-8")
    import build
    meta = json.loads((ru / "meta.json").read_text("utf-8"))
    day = dt.date.fromisoformat(meta["date"])
    kind = {"Топ новостей": "новости", "Видеожурнал": "видео", "Авторская колонка": "пост Колонки", "Лаборатория": "разбор Лаборатории", "Академия": "урок Академии"}
    fresh = [kind[x["title"]] for x in meta["sections"] if not x["stale"]]
    new = " и ".join(x for x in (", ".join(fresh[:-1]), fresh[-1]) if x) if fresh else ""
    fill = {"FRESH": "Всё в нём этой недели." if len(fresh) == len(meta["sections"]) else f"Этой недели в нём {new}, остальное из архива." if new else "Всё в нём из архива.",
            "DATE": f"{day.day} {build.T['ru']['months'][day.month - 1]}", "SUBJECT": meta["subject"], "LINE": meta["preheader"],
            "OLD_SUBJECT": f"Датаист № {meta['issue']}: {meta['subject']}", "OLD_LINE": " · ".join(x["count"] for x in meta["sections"])}
    for key, value in fill.items():
        text = text.replace(f"@@{key}@@", html.escape(value))
    # анимации разделов — те же файлы, что в письме
    for key, prefix in (("lab", "lab-"), ("ac", "academy-")):
        gif = next((p for p in sorted((ru / "img").glob(prefix + "*.gif"))), None)
        if gif:
            text = text.replace(f'src="" data-{key}-gif', f'src="{page.put(gif)}" data-{key}-gif').replace(f'srcset="" data-{key}-jpg', f'srcset="{page.put(gif.with_suffix(".jpg"))}" data-{key}-jpg')
    text = text.replace("const T=[];", "const T=" + json.dumps(covers(page), ensure_ascii=False) + ";")
    (out / "index.html").write_text(text, "utf-8")
    files = [f for f in out.rglob("*") if f.is_file()]
    print(len(files), "файлов,", round(sum(f.stat().st_size for f in files) / 1e6, 1), "МБ →", out)
