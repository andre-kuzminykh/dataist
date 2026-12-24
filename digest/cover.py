#!/usr/bin/env python3
"""Обложка номера: вертикальная картинка Лаборатории (cover_vertical.png) + название журнала + заголовок.

Голова робота перекрывает название, как на обложках журналов: робот всегда оранжевый, фон всегда фиолетовый,
поэтому вырезать его можно по разнице красного и синего — без нейросетей и ручной работы.

make(jobs) — рисует обложки одним запуском Chromium. jobs: [{art, out, title, lines, issue, date, brand}]
Нужны Pillow, numpy, Node и Playwright с Chromium. Если чего-то нет, build.py собирает письмо с прежней текстовой шапкой.
"""
import base64
import html
import io
import json
import re
import subprocess
import tempfile
from pathlib import Path

W, H = 640, 800                       # макет; файл вдвое больше — для чётких экранов
HEAD_AT = .138                        # верх головы — на этой доле высоты: закрывает нижнюю часть букв, название читается
HOLES, OTHERS = .09, .04              # доля просветов в контуре и чужого оранжевого рядом, с которой обложка ещё чистая


def _uri(im, fmt, **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()


def layers(art):
    """Картинка, обрезанная под 4:5 так, чтобы голова доставала до названия, и вырезанный робот поверх."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(art).convert("RGB")
    a = np.asarray(im, dtype=np.int16)
    diff = a[..., 0] - a[..., 2]                                   # красный минус синий: робот > 0, фон < 0
    body = diff > 60
    rows = body.sum(axis=1)
    wide = np.where(rows > im.width * .07)[0]
    top = int(wide[0]) if len(wide) else int(im.height * .27)
    cw = im.width; ch = round(cw * H / W)
    y = min(max(0, round(top - HEAD_AT * ch)), im.height - ch)
    if top - y > .2 * ch:                                          # робот низко или мелко — приблизить
        k = .86; cw2 = round(cw * k); ch2 = round(ch * k)
        cols = np.where(body.sum(axis=0) > 6)[0]
        cx = int((cols[0] + cols[-1]) / 2) if len(cols) else cw // 2
        x = min(max(0, cx - cw2 // 2), im.width - cw2)
        y = min(max(0, round(top - HEAD_AT * ch2)), im.height - ch2)
        box = (x, y, x + cw2, y + ch2)
    else:
        box = (0, y, cw, y + ch)
    alpha = np.clip((diff + 6) * 5, 0, 255).astype("uint8")
    m = Image.fromarray(alpha, "L")
    # берём только самого робота: всё, что соединено с макушкой (тёплый свет на колоннах и т. п. — не он);
    # чёрный визор и глаза внутри головы — тоже робот: заливаем всё, до чего не дойти снаружи. Считаем на уменьшенной копии.
    q = 4; small = Image.fromarray(((alpha > 120) * 255).astype("uint8"), "L").resize((im.width // q, im.height // q), Image.BOX).point(lambda v: 255 if v > 110 else 0)
    crown = np.where(body[top + 6])[0]; mid = int(np.median(crown)) if len(crown) else im.width // 2
    ImageDraw.floodfill(small, (min(mid // q, small.width - 1), (top + 14) // q), 128)
    robot = np.asarray(small) == 128
    back = Image.fromarray((robot * 255).astype("uint8"), "L").copy()   # copy: снимок из numpy только для чтения
    ImageDraw.floodfill(back, (0, 0), 64)
    inner = Image.fromarray(((np.asarray(back) == 0) * 255).astype("uint8"), "L").resize(im.size, Image.BILINEAR)
    near = Image.fromarray((robot * 255).astype("uint8"), "L").filter(ImageFilter.MaxFilter(5)).resize(im.size, Image.BILINEAR)
    m = np.asarray(m, dtype=np.float32) * (np.asarray(near, dtype=np.float32) / 255)
    m = Image.fromarray(np.maximum(m, np.asarray(inner)).astype("uint8"), "L").filter(ImageFilter.GaussianBlur(.6))
    # чистый ли контур там, где голова закрывает буквы названия: без просветов и без других оранжевых предметов рядом.
    # Нечистый — робот не вырезается, название просто лежит поверх картинки.
    hh = box[3] - box[1]
    y0, y1 = box[1] + int(.085 * hh), box[1] + int(.2 * hh)
    solid = np.asarray(m)[y0:y1] > 128
    wide = np.maximum.accumulate(solid, axis=1) & np.maximum.accumulate(solid[:, ::-1], axis=1)[:, ::-1]   # между краями
    full = wide | np.maximum.accumulate(solid, axis=0)                                                      # и под макушкой
    holes = float((full & ~solid).sum() / max(1, full.sum()))
    others = float((body[y0:y1] & ~full)[:, box[0]:box[2]].sum() / ((y1 - y0) * (box[2] - box[0])))
    if holes >= HOLES or others >= OTHERS:
        m = Image.new("L", im.size, 0)
    cut = im.convert("RGBA"); cut.putalpha(m)
    size = (W * 2, H * 2)
    return im.crop(box).resize(size, Image.LANCZOS), cut.crop(box).resize(size, Image.LANCZOS)


SHORT = re.compile(r"(?<!\S)(а|в|и|к|о|с|у|во|до|за|из|ко|на|не|ни|но|об|от|по|со|для|или|как|при|что|a|an|at|by|in|is|of|on|or|to|the|and|for) ", re.I)


def nobr(s):
    """Предлоги не висят в конце строки, «ИИ-агент» не рвётся по дефису."""
    s = SHORT.sub("\\1\u00a0", SHORT.sub("\\1\u00a0", s))
    return re.sub(r"(?<![\w-])((?:ИИ|AI)-[\w-]+)", r"<nobr>\1</nobr>", html.escape(s))


def page(j):
    art, cut = layers(j["art"])
    lines = "".join(f"<li>{nobr(x)}</li>" for x in j.get("lines", []))
    return f'''<!DOCTYPE html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;800;900&family=Playfair+Display:wght@800;900&display=block" rel="stylesheet">
<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{width:{W}px;height:{H}px;overflow:hidden;background:#0b0620;color:#fff;font-family:Inter,sans-serif}}
.l{{position:absolute;inset:0;width:{W}px;height:{H}px}}
.shade{{background:linear-gradient(180deg,rgba(9,4,28,.62) 0,rgba(9,4,28,0) 26%,rgba(9,4,28,0) 58%,rgba(9,4,28,.86) 80%,rgba(9,4,28,.97) 100%)}}
.low{{background:linear-gradient(180deg,rgba(9,4,28,0) 58%,rgba(9,4,28,.86) 80%,rgba(9,4,28,.97) 100%)}}
.top{{position:absolute;left:34px;right:34px;top:24px;display:flex;justify-content:space-between;font:600 21px/1 Inter}}
.mast{{position:absolute;left:34px;top:58px;font:900 100px/1 Inter;letter-spacing:-.035em;white-space:nowrap;transform-origin:0 0}}
.foot{{position:absolute;left:34px;right:34px;bottom:30px}}
h1{{font:900 50px/1.04 'Playfair Display',serif;letter-spacing:-.012em}}
ul{{list-style:none;margin-top:18px;padding-top:15px;border-top:1.5px solid rgba(255,255,255,.42);font:500 21.5px/1.38 Inter;color:#f4efff}}
nobr{{white-space:nowrap}}</style>
<img class="l" src="{_uri(art, 'JPEG', quality=94)}"><div class="l shade"></div>
<div class="top"><span>{html.escape(j["issue"])}</span><span>{html.escape(j["date"])}</span></div>
<div class="mast">{html.escape(j["brand"])}</div>
<img class="l" src="{_uri(cut, 'PNG')}"><div class="l low"></div>
<div class="foot"><h1>{nobr(j["title"])}</h1>{f"<ul>{lines}</ul>" if lines else ""}</div>
<script>document.fonts.ready.then(()=>{{const m=document.querySelector('.mast'),b=m.getBoundingClientRect().width;
m.style.fontSize=100*({W}-68)/b+'px';const h=document.querySelector('h1'),n=s=>{{h.style.fontSize=s+'px';return Math.round(h.getBoundingClientRect().height/(s*1.04))}};
let best=0,k=2;for(let s=58;s>=42&&!best;s-=1)if(n(s)<=2)best=s;for(let s=50;s>=32&&!best;s-=1)if(n(s)<=3){{best=s;k=3}}
best=best||32;k=n(best);let lo=200,hi={W}-68;while(hi-lo>2){{const m=(lo+hi)/2;h.style.width=m+'px';(n(best)<=k&&h.scrollWidth<=m+1)?hi=m:lo=m}}h.style.width=Math.ceil(hi)+'px';
document.body.dataset.ok=1}})</script>'''


JS = r"""const{chromium}=require('playwright'),fs=require('fs');(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
const b=await chromium.launch();await Promise.all(jobs.map(async j=>{const c=await b.newContext({viewport:{width:640,height:800},deviceScaleFactor:2});
const p=await c.newPage();await p.goto('file://'+j.html,{waitUntil:'networkidle'});await p.waitForSelector('body[data-ok]',{state:'attached'});await p.screenshot({path:j.png});await c.close()}));await b.close()})()"""


def make(jobs, quality=86):
    from PIL import Image
    with tempfile.TemporaryDirectory(prefix="cover-") as t:
        t = Path(t); todo = []
        for i, j in enumerate(jobs):
            (t / f"{i}.html").write_text(page(j), "utf-8")
            todo.append({"html": str(t / f"{i}.html"), "png": str(t / f"{i}.png")})
        (t / "jobs.json").write_text(json.dumps(todo)); (t / "shot.js").write_text(JS)
        subprocess.run(["node", str(t / "shot.js"), str(t / "jobs.json")], check=True, timeout=90)
        for j, x in zip(jobs, todo):
            Image.open(x["png"]).convert("RGB").save(j["out"], "JPEG", quality=quality, optimize=True, progressive=True)
