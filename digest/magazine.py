"""Веб-версия выпуска Датаиста — цифровая газета на весь экран.

render(ctx) → HTML-страница. Материалы те же, что в письме; их собирает build.py.
Газетная вёрстка: белый лист (в тёмной теме — чёрный), колонки разделены тонкими линиями, разделы открываются
жирной двойной линией, прямые углы, заголовки с засечками. Свой фон — только у рекламы.
Первая полоса: топ новостей | видеожурнал с плеером на странице | реклама ИИ-трансформации и содержание.
Дальше разделы различаются вёрсткой: колонка автора, Лаборатория (рамки-«видоискатели»), Академия (программа уроков).
"""
import html
import json
import re

MT = {
    "ru": {
        "tagline": "Еженедельный журнал об ИИ", "contents": "В этом выпуске",
        "nav": {"news": "Новости", "video": "Видео", "author": "Колонка", "research": "Лаборатория", "edu": "Академия"},
        "play": "Смотреть видео", "top": "Наверх", "prev": "Назад", "next": "Дальше",
        "skip": "Перейти к содержанию", "made": "Создано в", "issue": "Выпуск № {n}", "issue_short": "№ {n}", "next_up": "Далее", "language": "Язык",
        
        "archive": "Архив выпусков", "you": "Вы читаете", "close": "Закрыть",
    },
    "en": {
        "tagline": "The weekly AI magazine", "contents": "In this issue",
        "nav": {"news": "News", "video": "Video", "author": "Column", "research": "Lab", "edu": "Academy"},
        "play": "Watch the video", "top": "Back to top", "prev": "Back", "next": "Next",
        "skip": "Skip to content", "made": "Made in", "issue": "Issue No. {n}", "issue_short": "No. {n}", "next_up": "Up next", "language": "Language",
        
        "archive": "Issue archive", "you": "You’re reading", "close": "Close",
    },
}

CHEV = ('<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')
CROSS = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
         '<path d="M18 6 6 18M6 6l12 12"/></svg>')

UP = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
      'aria-hidden="true"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg>')

SOCIAL = {  # значки соцсетей — те же, что на dataist.ai/about
    "telegram": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.94 4.3 18.8 19.1c-.24 1.05-.86 1.31-1.73.82l-4.78-3.53-2.31 2.22c-.25.25-.47.47-.96.47l.34-4.86 8.85-8c.39-.34-.08-.53-.6-.19L6.68 12.92 1.97 11.45c-1.02-.32-1.04-1.02.22-1.51L20.6 2.84c.85-.32 1.6.19 1.34 1.46Z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13Zm1.78 13.02H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0Z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.4l-5.8-7.59-6.64 7.59H.47l8.6-9.83L0 1.15h7.6l5.24 6.93 6.06-6.93Zm-1.29 19.5h2.04L6.49 3.24H4.3l13.31 17.41Z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.5 6.19a3.02 3.02 0 0 0-2.12-2.14C19.5 3.55 12 3.55 12 3.55s-7.5 0-9.38.5A3.02 3.02 0 0 0 .5 6.19C0 8.07 0 12 0 12s0 3.93.5 5.81a3.02 3.02 0 0 0 2.12 2.14c1.88.5 9.38.5 9.38.5s7.5 0 9.38-.5a3.02 3.02 0 0 0 2.12-2.14C24 15.93 24 12 24 12s0-3.93-.5-5.81ZM9.55 15.57V8.43L15.82 12l-6.27 3.57Z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.6" cy="6.4" r=".6" fill="currentColor"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.53.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07Z"/></svg>',
}

SUN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
       '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2'
       'M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>')
MOON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>')
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'
ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
         'aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
FLASK = ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
         'aria-hidden="true"><path d="M19 5h10M21 5v13L9.5 37.5A4 4 0 0 0 13 43h22a4 4 0 0 0 3.5-5.5L27 18V5"/>'
         '<path d="M14.5 30h19"/><circle cx="20" cy="36" r="1.6" fill="currentColor"/><circle cx="27" cy="33" r="1.1" fill="currentColor"/></svg>')
CAP = ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
       'aria-hidden="true"><path d="M4 18 24 9l20 9-20 9z"/><path d="M12 22v10c0 3 5.4 6 12 6s12-3 12-6V22"/><path d="M44 18v11"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def nobr(s):
    """«ИИ-операционная» не рвётся по дефису."""
    return re.sub(r"(?<![\w-])((?:ИИ|AI)-[\w-]+)", r'<span class="nb">\1</span>', esc(s))


def ext(url):
    return f'href="{esc(url)}" target="_blank" rel="noopener"'


# ───────────────────────── блоки ─────────────────────────
def media(url, img, alt="", cls="media"):
    if not img:
        return ""
    return (f'<a class="{cls}" {ext(url)} tabindex="-1">'
            f'<img src="{esc(img)}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>')


def paras(ps, cls="p"):
    return "".join(f'<p class="{cls}">{esc(p)}</p>' for p in ps)


def cta(url, label, cls="cta"):
    return f'<a class="{cls}" {ext(url)}>{esc(label)}</a>'


def kick(title, live=False):
    """Заголовок колонки на первой полосе: жирная линия и подпись капителью."""
    return f'<div class="kick rv">{"<i class=live aria-hidden=true></i>" if live else ""}<span class="kt">{esc(title)}</span></div>'


def sec_head(title, icon="", extra=""):
    """Шапка раздела: двойная газетная линия и крупное название."""
    words = " ".join(f'<span class="w"><span style="--w:{i}">{esc(w)}</span></span>' for i, w in enumerate(title.split()))
    return f'<div class="sh rv">{icon}<h2 class="sh-t">{words}</h2>{extra}</div>'


def strip(items, label_prev, label_next):
    """Лента карточек с прокруткой и стрелками."""
    return (f'<div class="strip rv"><button class="st-b" type="button" data-d="-1" aria-label="{esc(label_prev)}">{ARROW}</button>'
            f'<ol class="st">{items}</ol>'
            f'<button class="st-b" type="button" data-d="1" aria-label="{esc(label_next)}">{ARROW}</button></div>')


def news_col(title, news):
    """Топ новостей: маленькая картинка слева, заголовок справа."""
    rows = "".join(
        f'''<li class="rv"><a class="nw" {ext(x["url"])} title="{esc(x["title"])}">
{f'<img src="{esc(x["img"])}" alt="" decoding="async">' if x.get("img") else '<span class="nw-ph"></span>'}
<span>{esc(x["title"])}</span></a></li>''' for x in news["items"])
    more = f'<a class="more rv" {ext(news["more"][1])}>{esc(news["more"][0])}</a>' if news.get("more") else ""
    return f'{kick(title, live=True)}<ol class="nws">{rows}</ol>{more}'


def video_col(title, videos, embed, mt):
    """Видеожурнал: ролики сами сменяют друг друга на главном экране, снизу — какие дальше; клик — смотреть на странице."""
    v0, lab, nx = videos[0], esc(mt["play"]), esc(mt["next_up"])
    inner = f'<img src="{esc(v0["cover"])}" alt="" decoding="async"><span class="pb">{PLAY}</span>'
    named = f'data-label="{lab}" aria-label="{lab}: {esc(v0["title"])}"'
    stage = (f'<button class="ph" type="button" data-id="{esc(v0["id"])}" {named}>{inner}</button>'
             if embed else f'<a class="ph" {ext(v0["url"])} {named}>{inner}</a>')
    nows = []
    for i, v in enumerate(videos):                     # все описания лежат друг на друге: высота блока не прыгает
        attrs = ' class="now-i on"' if i == 0 else ' class="now-i" aria-hidden="true"'
        text = f'<p class="now-p">{esc(v["text"])}</p>' if v.get("text") else ""
        nows.append(f'<div{attrs}><a class="now-t" {ext(v["url"])}>{esc(v["title"])}</a>{text}</div>')
    items = "".join(
        f'''<li style="--n:{i}"{' class="on"' if i == 0 else ''}><a {ext(v["url"])} data-id="{esc(v["id"])}" data-title="{esc(v["title"])}"
 data-url="{esc(v["url"])}"><span class="st-m" data-nx="{nx}"><img src="{esc(v["cover"])}" alt="" loading="lazy" decoding="async">
<span class="st-pb">{PLAY}</span></span><span class="st-t">{esc(v["title"])}</span></a></li>''' for i, v in enumerate(videos))
    rotate = " data-rotate" if len(videos) > 1 else ""
    return f'''{kick(title)}<div class="vid"{rotate}>
<div class="player rv" data-embed="{1 if embed else 0}">{stage}<span class="vid-prog" aria-hidden="true"><i></i></span></div>
<div class="now rv">{"".join(nows)}</div>
{strip(items, mt["prev"], mt["next"]) if len(videos) > 1 else ''}</div>'''


def lead_col(title, items, mt):
    """Центр первой полосы без видео: главный материал крупно и лента остальных."""
    a = items[0]
    rest = "".join(f'''<li style="--n:{i}"><a {ext(x["url"])}><span class="st-m">{f'<img src="{esc(x["img"])}" alt="" loading="lazy" decoding="async">' if x.get("img") else ''}</span>
<span class="st-t">{esc(x["title"])}</span></a></li>''' for i, x in enumerate(items[1:]))
    return f'''{kick(title)}<div class="vid">
<div class="rv">{media(a["url"], a.get("img"), a["title"], "media lp-m")}</div>
<div class="now rv"><a class="now-t" {ext(a["url"])}>{esc(a["title"])}</a>{paras(a["paras"], "now-p")}</div>
{strip(rest, mt["prev"], mt["next"]) if rest else ''}</div>'''


def ad_video(ad, cls):
    return (f'<a class="{cls}" {ext(ad["url"])} tabindex="-1">'
            f'<video class="ad-video" src="{esc(ad["mp4"])}" poster="{esc(ad["poster"])}" muted loop playsinline preload="metadata" '
            f'autoplay aria-label="{esc(ad["title"])}"></video></a>')


def ait_card(ad):
    """Реклама ИИ-трансформации в правой колонке первой полосы."""
    return f'''<aside class="ad rv" aria-label="{esc(ad["kicker"])}">{ad_video(ad, "ad-m")}
<div class="ad-b"><div class="ad-k">{esc(ad["kicker"])}</div><h3 class="ad-t">{nobr(ad["title"])}</h3>
<p class="ad-p">{nobr(ad["text"])}</p><a class="pill" {ext(ad["url"])}>{esc(ad["cta"])}</a></div></aside>'''


def nr_band(ad):
    return f'''<section class="band rv" aria-label="{esc(ad["kicker"])}"><i class="cv cv-t" aria-hidden="true"></i><i class="cv cv-b" aria-hidden="true"></i><div class="glow" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="wrap band-in">{ad_video(ad, "band-m rv")}
<div class="band-b rv"><div class="ad-k"><span class="nr">Nr</span>{esc(ad["kicker"])}</div>
<h2 class="band-t">{nobr(ad["title"])}</h2><p class="band-p">{nobr(ad["text"])}</p>
<a class="pill" {ext(ad["url"])}>{esc(ad["cta"])}</a></div></div></section>'''


def dropcap(ps):
    """Первый абзац с буквицей отдельным элементом — чтобы её можно было анимировать."""
    if not ps:
        return ""
    first, k = ps[0], 1
    while k < len(first) and not first[k - 1].isalnum():
        k += 1
    return f'<p class="p"><span class="dc">{esc(first[:k])}</span>{esc(first[k:])}</p>' + paras(ps[1:])


def author_sec(title, items, ctx):
    """Авторская колонка: главный пост с буквицей и лента остальных справа."""
    a, rest = items[0], items[1:]
    side = "".join(f'''<article class="au-i rv">{media(x["url"], x.get("img"), x["title"], "media au-im") or '<span class="au-ph" aria-hidden="true">“</span>'}
<h3 class="au-it"><a {ext(x["url"])}>{esc(x["title"])}</a></h3></article>''' for x in rest)
    by = (f'<span class="sh-by"><img src="{esc(ctx["avatar"])}" alt="" width="44" height="44"><span>{esc(ctx["sign"])}</span></span>')
    return f'''<section class="wrap sec" id="author" data-spy>{sec_head(title, extra=by)}
<div class="cols au"><article class="au-lead rv">{media(a["url"], a.get("img"), a["title"])}
<h3 class="au-lt"><a {ext(a["url"])}>{esc(a["title"])}</a></h3><div class="au-tx">{dropcap(a["paras"])}</div>{cta(a["url"], a["cta"])}</article>
{f'<div class="au-side">{side}</div>' if side else ''}</div></section>'''


def lab_sec(title, items, mt):
    """Лаборатория: картинки в рамках-«видоискателях», техничные заголовки, сетка в три колонки."""
    a, rest = items[0], items[1:]
    cards = "".join(f'''<article class="lb-c rv"><div class="xh">{media(x["url"], x.get("img"), x["title"])}</div>
<h3 class="lb-t"><a {ext(x["url"])}>{esc(x["title"])}</a></h3>
{paras(x["paras"], "lb-p")}{cta(x["url"], x["cta"])}</article>''' for x in rest)
    return f'''<section class="wrap sec" id="research" data-spy>{sec_head(title, f'<span class="sh-ic">{FLASK}</span>')}
<article class="lb-f rv"><div class="xh">{media(a["url"], a.get("img"), a["title"])}</div>
<div class="lb-fb"><h3 class="lb-ft"><a {ext(a["url"])}>{esc(a["title"])}</a></h3>
{paras(a["paras"], "lb-p")}{cta(a["url"], a["cta"])}</div></article>
{f'<div class="lb-g">{cards}</div>' if cards else ''}</section>'''


def academy_sec(title, items, mt):
    """Академия: главный урок и программа — уроки списком в две колонки."""
    a, rest = items[0], items[1:]
    lessons = "".join(f'''<article class="ac-i rv"><div class="pg">{media(x["url"], x.get("img"), x["title"])}
<div><h3 class="ac-t"><a {ext(x["url"])}><span class="hl">{esc(x["title"])}</span></a></h3>
{paras(x["paras"], "ac-p")}{cta(x["url"], x["cta"])}</div></div></article>''' for x in rest)
    return f'''<section class="wrap sec" id="edu" data-spy>{sec_head(title, f'<span class="sh-ic">{CAP}</span>')}
<article class="ac-f rv">{media(a["url"], a.get("img"), a["title"])}
<div class="ac-fb"><h3 class="ac-ft"><a {ext(a["url"])}><span class="hl">{esc(a["title"])}</span></a></h3>
{paras(a["paras"], "ac-p")}{cta(a["url"], a["cta"])}</div></article>
{f'<div class="ac-l">{lessons}</div>' if lessons else ''}</section>'''


# ───────────────────────── оформление ─────────────────────────
CSS = r"""
:root{--bg:#fff;--ink:#0a0a0a;--text:#1d1d1f;--body:#3a3a3c;--muted:#6e6e73;--dim:#a1a1a6;--line:#dcdce0;--soft:#f2f2f4;
  --hdr:rgba(255,255,255,.92);--ghost:#ededf0;
  --sans:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --serif:'Playfair Display',Georgia,'Times New Roman',serif;
  --mono:'Space Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace;
  --gut:clamp(16px,3.2vw,48px);--max:1480px;--ease:cubic-bezier(.2,.8,.2,1);--top:64px;--colgap:clamp(18px,1.9vw,30px)}
html[data-theme="dark"]{--bg:#0a0a0b;--ink:#f5f5f7;--text:#ececf0;--body:#c7c7cc;--muted:#8e8e93;--dim:#636366;--line:#2c2c2f;
  --soft:#161618;--hdr:rgba(10,10,11,.9);--ghost:#18181a;color-scheme:dark}
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:12px;-webkit-text-size-adjust:100%;overflow-x:hidden;overflow-x:clip}
main{overflow-x:clip}   /* то, что во время анимации выходит за край (страница в Академии), не даёт листать вбок */
body{margin:0;background:var(--bg);color:var(--text);font:400 16px/1.6 var(--sans);-webkit-font-smoothing:antialiased;
  transition:background-color .5s var(--ease),color .5s var(--ease)}
a{color:inherit;text-decoration:none}
img,video{display:block;max-width:100%}
button{font:inherit;color:inherit}
h1,h2,h3{margin:0}
:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.nb{white-space:nowrap}
.wrap{max-width:var(--max);margin:0 auto;padding:0 var(--gut)}
.skip{position:absolute;left:-9999px;top:8px;z-index:100;background:var(--ink);color:var(--bg);padding:10px 16px;
  font:700 12px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase}
.skip:focus{left:16px}

/* появление при прокрутке */
html.js .rv{opacity:0;transform:translateY(22px);transition:opacity .9s var(--ease) var(--d,0s),transform .9s var(--ease) var(--d,0s)}
html.js .rv.in{opacity:1;transform:none}
.media{display:block;position:relative;overflow:hidden;background:var(--soft);aspect-ratio:16/9}
.media img{width:100%;height:100%;object-fit:cover;transition:transform 1.2s var(--ease)}
.media:hover img,article:hover .media img{transform:scale(1.04)}
html.js .rv .media{clip-path:inset(0 0 100% 0);transition:clip-path 1.2s var(--ease) var(--d,0s)}
html.js .rv.in .media{clip-path:inset(0)}
h3 a,.now-t{background:linear-gradient(currentColor,currentColor) 0 100%/0 1.5px no-repeat;transition:background-size .5s var(--ease)}
h3 a:hover,.now-t:hover{background-size:100% 1.5px}
.cta{display:inline-block;margin-top:14px;font:700 11px/1 var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--ink);
  padding-bottom:4px;border-bottom:1.5px solid currentColor;transition:opacity .2s}
.cta:hover{opacity:.6}
.pill{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:#fff;color:#000;font:700 15px/1 var(--sans);padding:16px 24px;
  border-radius:999px;position:relative;overflow:hidden;isolation:isolate;transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.pill:hover{transform:translateY(-2px);box-shadow:0 12px 30px rgba(160,113,255,.35)}

/* шапка сайта */
.top{position:relative;z-index:50;background:var(--bg);border-bottom:1px solid var(--line);transition:background-color .5s var(--ease)}   /* шапка не едет за страницей */
.top-in{height:var(--top);display:flex;align-items:center;gap:24px}
.brand{display:flex;align-items:center;gap:12px;color:var(--ink);flex:none}
.mk{width:32px;height:32px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;font:700 14px/1 var(--mono);
  transition:transform .3s var(--ease),background-color .5s var(--ease),color .5s var(--ease)}
.brand:hover .mk{transform:scale(1.05)}
.nav{display:flex;gap:clamp(14px,1.8vw,26px);margin:0 auto;overflow-x:auto;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav a{font:700 11px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);padding:9px 0 7px;border-bottom:2px solid transparent;
  white-space:nowrap;transition:color .25s,border-color .25s}
.nav a:hover{color:var(--ink)}
.nav a.on{color:var(--ink);border-bottom-color:var(--ink)}
.tools{display:flex;align-items:center;gap:14px;flex:none}
.lang{display:flex;align-items:center;gap:7px;font:700 13px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;user-select:none}
.lang .on{color:var(--ink)}
.lang a,.lang .off{color:var(--muted);transition:color .2s}
.lang a:hover{color:var(--ink)}
.lang .off{opacity:.5}
.lang .sep{color:var(--muted);opacity:.4}
.lang a:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.arch-btn{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;transition:color .2s}
.arch-btn:hover,.arch-btn[aria-expanded="true"]{color:var(--ink)}
.arch-btn:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.arch-btn .chev{width:12px;height:12px;flex:none;transition:transform .25s var(--ease)}
.arch-btn[aria-expanded="true"] .chev{transform:rotate(180deg)}
.iss .arch-btn{font:inherit;letter-spacing:inherit;text-transform:inherit;color:inherit;border-bottom:1px dashed currentColor;margin-bottom:-1px}
.arch{position:fixed;z-index:80;background:var(--bg);color:var(--ink);border:1px solid var(--ink);box-shadow:0 22px 60px rgba(0,0,0,.18);
  overflow:auto;overscroll-behavior:contain;padding:0 18px 6px;opacity:0;transform:translateY(-6px);transition:opacity .18s ease,transform .25s var(--ease)}
.arch.open{opacity:1;transform:none}
.arch-h{position:sticky;top:0;z-index:1;display:flex;flex-wrap:wrap;align-items:center;gap:12px;background:var(--bg);padding:16px 0 12px;
  border-bottom:4px solid var(--ink)}
.arch-h::after{content:"";position:absolute;left:0;right:0;bottom:-8px;height:1px;background:var(--ink)}
.arch-h b{flex:1;font:800 22px/1 var(--sans);letter-spacing:-.035em}
.arch-x{all:unset;cursor:pointer;width:30px;height:30px;display:grid;place-items:center;color:var(--muted)}
.arch-x:hover{color:var(--ink)}
.arch-x:focus-visible{outline:2px solid var(--ink)}
.arch-x svg{width:16px;height:16px}
.arch-y{display:flex;gap:6px;width:100%}
.arch-y button{all:unset;cursor:pointer;font:700 11px/1 var(--mono);letter-spacing:.14em;padding:7px 10px;border:1px solid var(--line);color:var(--muted)}
.arch-y button:hover{color:var(--ink);border-color:var(--ink)}
.arch-y button[aria-selected="true"]{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.arch-y button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.arch-l{list-style:none;margin:8px 0 0;padding:0}
.arch-l li+li{border-top:1px solid var(--line)}
.arch-i{display:grid;grid-template-columns:52px minmax(0,1fr) auto;gap:6px 12px;align-items:baseline;padding:14px 2px}
a.arch-i{color:var(--ink)}
a.arch-i:hover .arch-d{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
a.arch-i:focus-visible{outline:2px solid var(--ink);outline-offset:-2px}
.arch-n{font:700 11px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.arch-d{font:800 20px/1.15 var(--serif);color:var(--ink)}
.arch-tag{font:700 9px/1 var(--mono);letter-spacing:.16em;text-transform:uppercase;padding:5px 7px;background:var(--ink);color:var(--bg);white-space:nowrap}
.arch-go{font:700 14px/1 var(--mono);color:var(--muted)}
#theme{all:unset;cursor:pointer;width:34px;height:34px;display:grid;place-items:center;color:var(--muted);transition:color .2s}
#theme:hover{color:var(--ink)}
#theme:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
#theme svg{width:18px;height:18px;display:block}
#theme .t-d{display:block}
#theme .t-l{display:none}
html[data-theme="dark"] #theme .t-d{display:none}
html[data-theme="dark"] #theme .t-l{display:block}

/* первая полоса: шапка газеты */
.iss{position:relative;display:flex;justify-content:space-between;gap:16px;padding:10px 0;margin-top:14px;
  font:700 11px/1.3 var(--mono);letter-spacing:.18em;text-transform:uppercase;color:var(--ink)}
.mast{display:flex;justify-content:space-between;margin-top:clamp(14px,2.2vw,32px);font:800 min(15.4vw,232px)/.8 var(--sans);letter-spacing:-.04em;
  color:var(--ink);overflow:hidden;padding:.02em 0 .05em}
.mast span{display:block}
.rule{position:relative;height:7px;margin-top:12px}
.ticker{overflow:hidden;background:var(--ink);color:var(--bg);margin-top:10px}
.tk{display:flex;width:max-content;animation:tk 90s linear infinite}
.ticker:hover .tk{animation-play-state:paused}
.tk span{display:flex;align-items:center;gap:20px;padding:12px 20px 12px 0;font:700 11px/1 var(--mono);letter-spacing:.12em;text-transform:uppercase;white-space:nowrap}
.tk span:first-child{padding-left:20px}
.tk a:hover{text-decoration:underline;text-underline-offset:3px}
.tk b{opacity:.45}
@keyframes tk{to{transform:translateX(-50%)}}

/* колонки первой полосы */
.spread{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,6fr) minmax(0,3fr);padding-top:22px}
.spread>*{padding:0 var(--colgap)}
.spread>*:first-child{padding-left:0}
.spread>*:last-child{padding-right:0}
.spread>*+*{border-left:1px solid var(--line)}
.kick{position:relative;display:flex;align-items:center;gap:10px;padding-top:13px;margin-bottom:14px;
  font:700 12px/1.2 var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--ink)}
.live{width:8px;height:8px;border-radius:50%;background:#ff3b30;position:relative;flex:none}
.live::after{content:"";position:absolute;inset:-4px;border-radius:50%;border:1.5px solid #ff3b30;animation:ping 1.8s var(--ease) infinite}
@keyframes ping{from{transform:scale(.6);opacity:1}to{transform:scale(1.6);opacity:0}}

/* топ новостей */
.nws{list-style:none;margin:0;padding:0}
.nw{display:grid;grid-template-columns:72px minmax(0,1fr);gap:12px;align-items:start;padding:11px 0}
.nws li+li .nw{border-top:1px solid var(--line)}
.nws li:first-child .nw{padding-top:2px}
.nw img,.nw-ph{width:72px;height:48px;object-fit:cover;background:var(--soft);transition:filter .4s}
.nw span{display:block;font:700 15px/1.3 var(--serif);color:var(--ink)}
.nw:hover span{text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
.nw:hover img{filter:contrast(1.08) saturate(1.1)}
.more{display:inline-block;margin-top:12px;font:700 11px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--ink);
  padding-bottom:4px;border-bottom:1.5px solid currentColor}
.more:hover{opacity:.6}

/* видеожурнал */
.player{position:relative;width:min(100%,calc((100vh - 500px) * 16 / 9));min-width:min(100%,440px);margin:0 auto;aspect-ratio:16/9;overflow:hidden;background:#000}
.player iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.ph{all:unset;cursor:pointer;position:absolute;inset:0;display:block}
.ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform 1.2s var(--ease),filter .6s,opacity .9s ease}
.ph img.in{opacity:0}
.vid.rot .ph img{animation:kb 8s linear both}
.vid.rot.held .ph img{animation-play-state:paused}
@keyframes kb{from{scale:1}to{scale:1.08}}
.vid-prog{position:absolute;left:0;right:0;bottom:0;z-index:2;height:3px;background:rgba(255,255,255,.22);pointer-events:none;display:none}
.vid.rot .vid-prog{display:block}
.vid.playing .vid-prog,.vid.playing .ph{display:none}
.vid-prog i{display:block;height:100%;background:#fff;transform-origin:0 50%;transform:scaleX(var(--p,0))}
.ph:hover img{transform:scale(1.03);filter:brightness(.9)}
.pb{position:absolute;left:50%;top:50%;width:clamp(58px,5.4vw,82px);height:clamp(58px,5.4vw,82px);transform:translate(-50%,-50%);
  border-radius:50%;background:rgba(255,255,255,.95);color:#0a0a0a;display:grid;place-items:center;box-shadow:0 18px 50px rgba(0,0,0,.35);transition:transform .45s var(--ease)}
.pb svg{width:38%;height:38%;margin-left:6%}
.pb::after{content:"";position:absolute;inset:-10px;border-radius:50%;border:1px solid rgba(255,255,255,.75);animation:pulse 2.4s var(--ease) infinite}
@keyframes pulse{from{transform:scale(.9);opacity:1}to{transform:scale(1.35);opacity:0}}
.ph:hover .pb{transform:translate(-50%,-50%) scale(1.08)}
.ph:focus-visible{outline:3px solid #fff;outline-offset:-6px}
.now{display:grid;padding-top:14px}
.now-i{grid-area:1/1;min-width:0;opacity:0;visibility:hidden;transform:translateY(10px);
  transition:opacity .4s ease,transform .5s var(--ease),visibility 0s linear .4s}
.now-i.on{opacity:1;visibility:visible;transform:none;transition:opacity .6s ease .12s,transform .8s var(--ease) .12s,visibility 0s}
.now-t{display:inline;font:800 clamp(22px,2vw,30px)/1.16 var(--serif);color:var(--ink)}
.now-p{margin:10px 0 0;font:400 15px/1.55 var(--sans);color:var(--body)}
.lp-m{max-height:calc(100vh - 500px)}
.strip{display:flex;align-items:flex-start;gap:10px;margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}
.st{list-style:none;margin:0;padding:0;flex:1;min-width:0;display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - 28px) / 3);gap:14px;
  overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;scroll-behavior:smooth}
.st::-webkit-scrollbar{display:none}
.st li{scroll-snap-align:start;min-width:0}
.st a{display:block}
.st-m{position:relative;display:block;aspect-ratio:16/9;overflow:hidden;background:var(--soft)}
.st-m img{width:100%;height:100%;object-fit:cover;transition:transform .8s var(--ease)}
.st a:hover .st-m img{transform:scale(1.05)}
.st-pb{position:absolute;left:7px;bottom:7px;width:24px;height:24px;border-radius:50%;background:rgba(255,255,255,.94);color:#0a0a0a;display:grid;place-items:center}
.st-pb svg{width:11px;height:11px;margin-left:1px}
.st li.on .st-m{outline:2px solid var(--ink);outline-offset:2px}
.st-m::before{content:attr(data-nx);position:absolute;left:6px;top:6px;z-index:2;padding:4px 6px 3px;background:var(--ink);color:var(--bg);
  font:700 9px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;opacity:0;transform:translateY(-4px);pointer-events:none;
  transition:opacity .35s ease,transform .45s var(--ease)}
.st li.nx .st-m::before{opacity:1;transform:none}
.st-t{display:block;margin-top:8px;font:700 13.5px/1.3 var(--serif);color:var(--ink)}
.st-b{all:unset;cursor:pointer;flex:none;width:32px;height:32px;margin-top:20px;display:grid;place-items:center;color:var(--ink);border:1px solid var(--ink);
  transition:background-color .2s,color .2s,opacity .2s}
.st-b:hover{background:var(--ink);color:var(--bg)}
.st-b[disabled]{opacity:.2;cursor:default;background:none;color:var(--ink)}
.st-b svg{width:15px;height:15px}
.st-b[data-d="-1"] svg{transform:rotate(180deg)}
.st-b:focus-visible{outline:2px solid var(--ink);outline-offset:2px}

/* правая колонка: реклама и содержание */
.rail{display:flex;flex-direction:column;gap:22px}
.ad{background:#060606;color:#fff}
.ad-m{display:block}
.ad-m video,.band-m video{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#000}
.ad-m video{aspect-ratio:4/5;background:#060606}   /* ИИ-трансформация: вертикальный ролик с крупным заголовком */
.ad-b{padding:16px 18px 20px}
.ad-k{display:flex;align-items:center;gap:10px;font:700 10px/1.3 var(--mono);letter-spacing:.2em;text-transform:uppercase;color:#a1a1a6}
.ad-t{margin-top:8px;font:800 clamp(18px,1.4vw,22px)/1.15 var(--sans);letter-spacing:-.03em;color:#fff}
.ad-p{margin:8px 0 0;font:400 13.5px/1.5 var(--sans);color:#b9b9c0}
.ad-b{container-type:inline-size}
.ad .pill{display:flex;width:100%;margin-top:14px;padding:13px 14px;white-space:nowrap;font-size:13px;font-size:clamp(12px,calc((100cqi - 50px) / 15.8),15px)}
.ad .pill:hover{box-shadow:0 12px 30px rgba(255,138,51,.35)}


/* разделы */
.sec{padding-top:clamp(64px,7vw,112px)}
.sh{display:flex;align-items:center;gap:18px;padding-top:22px;margin-bottom:clamp(26px,3vw,44px);position:relative}
.sh-t{font:800 clamp(42px,5vw,80px)/.95 var(--sans);letter-spacing:-.045em;color:var(--ink)}
.sh-ic{width:clamp(46px,4vw,60px);height:clamp(46px,4vw,60px);flex:none;display:grid;place-items:center;border:2px solid var(--ink);color:var(--ink)}
.sh-ic svg{width:60%;height:60%}
.sh-by{margin-left:auto;display:flex;align-items:center;gap:12px;font:700 11px/1.3 var(--mono);letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.sh-by img{width:44px;height:44px;border-radius:50%;object-fit:cover;flex:none}
.cols{display:grid}
.cols>*{padding:0 clamp(20px,2.4vw,40px)}
.cols>*:first-child{padding-left:0}
.cols>*:last-child{padding-right:0}
.cols>*+*{border-left:1px solid var(--line)}

/* авторский канал — колонка автора */
.au{grid-template-columns:minmax(0,7fr) minmax(0,5fr)}
.au-lt{margin-top:24px;font:800 clamp(30px,3.1vw,50px)/1.06 var(--serif);letter-spacing:-.01em;color:var(--ink);text-wrap:balance}
.au-tx p{margin:14px 0 0;font:400 18px/1.7 var(--sans);color:var(--body);text-wrap:pretty}
.dc{float:left;font:800 3.5em/.8 var(--serif);margin:.07em .1em 0 0;color:var(--ink)}
.au-side{display:flex;flex-direction:column}
.au-i{display:grid;grid-template-columns:140px minmax(0,1fr);gap:18px;align-items:center;padding:16px 0;border-bottom:1px solid var(--line)}
.au-i:first-child{padding-top:0}
.au-ph{display:grid;place-items:center;aspect-ratio:16/9;background:var(--soft);font:800 60px/1 var(--serif);color:var(--muted);padding-top:18px}
.au-it{font:700 clamp(17px,1.35vw,21px)/1.25 var(--serif);color:var(--ink)}

/* лаборатория — рамки-«видоискатели» */
.xh{--c:var(--ink);position:relative;padding:9px;overflow:hidden}
.xh::before{content:"";position:absolute;inset:0;pointer-events:none;color:var(--c);background:
  linear-gradient(currentColor,currentColor) 0 0/16px 1.5px no-repeat,linear-gradient(currentColor,currentColor) 0 0/1.5px 16px no-repeat,
  linear-gradient(currentColor,currentColor) 100% 0/16px 1.5px no-repeat,linear-gradient(currentColor,currentColor) 100% 0/1.5px 16px no-repeat,
  linear-gradient(currentColor,currentColor) 0 100%/16px 1.5px no-repeat,linear-gradient(currentColor,currentColor) 0 100%/1.5px 16px no-repeat,
  linear-gradient(currentColor,currentColor) 100% 100%/16px 1.5px no-repeat,linear-gradient(currentColor,currentColor) 100% 100%/1.5px 16px no-repeat}
.lb-f{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(24px,3.4vw,56px);align-items:center;
  padding-bottom:clamp(28px,3vw,44px);border-bottom:1px solid var(--line)}
.lb-ft{margin-top:0;font:800 clamp(28px,2.8vw,44px)/1.05 var(--sans);letter-spacing:-.04em;color:var(--ink);text-wrap:balance}
.lb-p{margin:10px 0 0;font:400 15px/1.58 var(--sans);color:var(--body)}
.lb-f .lb-p{font-size:16.5px}
/* карточки Лаборатории и уроки Академии — одна сетка: колонки равной ширины через промежуток (у всех картинок один размер),
   линии между колонками и под карточками рисует ::before — посередине промежутка и без разрывов */
.lb-g,.ac-l{--cg:clamp(36px,3.8vw,60px);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:var(--cg)}
.lb-c,.ac-i{position:relative;padding:clamp(24px,2.6vw,36px) 0}
.lb-c::before,.ac-i::before{content:"";position:absolute;top:0;bottom:0;left:calc(var(--cg) / -2);right:calc(var(--cg) / -2);pointer-events:none;
  border-left:1px solid var(--line);border-bottom:1px solid var(--line)}
.lb-c:nth-child(3n+1)::before,.ac-i:nth-child(3n+1)::before{left:0;border-left:0}
.lb-c:nth-child(3n)::before,.ac-i:nth-child(3n)::before{right:0}
.lb-c .lb-t{margin-top:16px}
.lb-t{margin-top:10px;font:800 clamp(19px,1.5vw,23px)/1.18 var(--sans);letter-spacing:-.025em;color:var(--ink)}

/* академия — программа уроков */
.ac-f{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(24px,3.4vw,56px);align-items:center;
  padding-bottom:clamp(28px,3vw,44px);border-bottom:3px solid var(--ink)}
.ac-ft{margin-top:0;font:800 clamp(28px,2.8vw,44px)/1.08 var(--serif);color:var(--ink);text-wrap:balance}
.ac-p{margin:10px 0 0;font:400 15px/1.58 var(--sans);color:var(--body)}
.ac-f .ac-p{font-size:16.5px}
.ac-t{margin-top:16px;font:700 clamp(18px,1.45vw,22px)/1.22 var(--serif);color:var(--ink)}
.ac-i .cta{margin-top:12px}

/* Нейроний — реклама во всю ширину */
.band{position:relative;overflow:hidden;background:#07060a;color:#fff;padding:clamp(56px,6vw,96px) 0;margin-top:clamp(64px,7vw,112px)}
.glow{position:absolute;inset:-20%;opacity:.8;pointer-events:none}   /* мягкие пятна света — градиентом, без размытия слоя */
.glow i{position:absolute;border-radius:50%;animation:drift 18s ease-in-out infinite alternate;will-change:transform}
.glow i:nth-child(1){width:66%;height:86%;left:-4%;top:-1%;background:radial-gradient(closest-side,rgba(109,40,217,.95),rgba(109,40,217,.45) 45%,rgba(109,40,217,0));animation-duration:19s}
.glow i:nth-child(2){width:56%;height:76%;left:31%;top:18%;background:radial-gradient(closest-side,rgba(219,39,119,.85),rgba(219,39,119,.38) 45%,rgba(219,39,119,0));animation-duration:23s;animation-delay:-6s}
.glow i:nth-child(3){width:54%;height:72%;left:53%;top:-8%;background:radial-gradient(closest-side,rgba(249,115,22,.85),rgba(249,115,22,.36) 45%,rgba(249,115,22,0));animation-duration:27s;animation-delay:-12s}
@keyframes drift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(6%,8%) scale(1.12)}100%{transform:translate(-6%,-4%) scale(.94)}}
.band::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(7,6,10,.15),rgba(7,6,10,.55))}
.band-in{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(28px,4vw,72px);align-items:center}
.band-m{display:block;box-shadow:0 30px 80px rgba(0,0,0,.45)}
.nr{display:inline-grid;place-items:center;width:28px;height:28px;border:1px solid rgba(255,255,255,.45);border-radius:7px;
  font:700 13px/1 var(--sans);letter-spacing:-.05em;color:#fff;text-transform:none}
.band-t{margin-top:18px;font:800 clamp(30px,3.6vw,56px)/1.04 var(--sans);letter-spacing:-.045em;text-wrap:balance}
.band-p{margin:18px 0 0;font:400 17px/1.6 var(--sans);color:rgba(255,255,255,.78);max-width:46ch}
.band .pill{margin-top:28px}

/* подвал */
.ft{padding:clamp(56px,7vw,104px) 0 40px}
.ft-mark{display:flex;justify-content:space-between;font:800 min(15.4vw,232px)/.8 var(--sans);letter-spacing:-.04em;color:var(--ghost);
  padding-bottom:.04em;user-select:none;transition:color .5s var(--ease)}
.ft-row{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:18px 28px;border-top:1px solid var(--ink);
  margin-top:clamp(18px,2vw,28px);padding-top:18px;font:700 11px/1.4 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--ink)}
.soc{display:flex;flex-wrap:wrap;gap:4px}
.soc a{width:38px;height:38px;display:grid;place-items:center;border-radius:50%;color:var(--ink);
  transition:background-color .25s,color .25s,transform .35s var(--ease)}
.soc a svg{width:19px;height:19px}
.soc a:hover{background:var(--ink);color:var(--bg);transform:translateY(-2px)}
.soc a:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.up{width:46px;height:46px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;
  transition:transform .35s var(--ease),box-shadow .35s var(--ease)}
.up svg{width:20px;height:20px;transition:transform .35s var(--ease)}
.up:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(0,0,0,.22)}
.up:hover svg{transform:translateY(-2px)}
.up:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
.made{display:inline-flex;align-items:center;gap:8px;color:var(--muted);justify-self:center}
.ft-row .soc{justify-self:start}
.ft-row .up{justify-self:end}
.made b{color:var(--ink)}
.made .nr{width:22px;height:22px;font-size:11px;border-color:var(--dim);color:var(--ink);border-radius:5px}

/* ═════════ анимация: у каждого раздела своя ═════════ */
@keyframes rise{from{opacity:0;transform:translateY(16px)}}
@keyframes pop{from{opacity:0;transform:translate(-50%,-50%) scale(0)}to{opacity:1;transform:translate(-50%,-50%) scale(1)}}
@keyframes scan{0%{top:9px;opacity:1}88%{opacity:1}100%{top:calc(100% - 11px);opacity:0}}
@keyframes prog{0%{transform:scaleX(0);opacity:1}70%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}

/* строка выпуска: линейки прочерчиваются навстречу, буквы сходятся */
.iss::before,.iss::after{content:"";position:absolute;left:0;right:0;height:1px;background:var(--ink)}
.iss::before{top:0;transform-origin:0 50%}
.iss::after{bottom:0;transform-origin:100% 50%}
html.js .iss::before,html.js .iss::after{transform:scaleX(0);transition:transform 1.1s cubic-bezier(.7,0,.2,1)}
html.js .iss::after{transition-delay:.12s}
html.js .iss>*{opacity:0;letter-spacing:.55em;transition:opacity .9s ease .35s,letter-spacing 1.3s var(--ease) .3s}
html.js.ready .iss::before,html.js.ready .iss::after{transform:none}
html.js.ready .iss>*{opacity:1;letter-spacing:inherit}

/* название: бледные буквы поднимаются, потом снизу заливаются краской, как при печати */
html.js .mast span{transform:translateY(108%) rotate(4deg);transform-origin:0 100%;
  transition:transform 1.2s cubic-bezier(.2,.9,.2,1) calc(var(--i) * 75ms + 80ms)}
html.js.ready .mast span{transform:none}
@supports ((-webkit-background-clip:text) or (background-clip:text)){
  html.js .mast span{color:transparent;padding:.08em .14em .12em;margin:-.08em -.14em -.12em;
    background:linear-gradient(var(--ink),var(--ink)) 0 100%/100% 0 no-repeat,linear-gradient(var(--line),var(--line));
    -webkit-background-clip:text;background-clip:text;
    transition:transform 1.2s cubic-bezier(.2,.9,.2,1) calc(var(--i) * 75ms + 80ms),background-size .9s cubic-bezier(.7,0,.2,1) calc(var(--i) * 85ms + 1s)}
  html.js.ready .mast span{background-size:100% 100%,auto}
}
/* двойная линейка: толстая слева, тонкая справа; бегущая строка выезжает шторкой */
.rule::before,.rule::after{content:"";position:absolute;left:0;right:0;background:var(--ink)}
.rule::before{top:0;height:3px;transform-origin:0 50%}
.rule::after{bottom:0;height:1px;transform-origin:100% 50%}
html.js .rule::before,html.js .rule::after{transform:scaleX(0);transition:transform 1.3s cubic-bezier(.7,0,.2,1) .5s}
html.js .rule::after{transition-delay:.65s}
html.js.ready .rule::before,html.js.ready .rule::after{transform:none}
html.js .ticker{clip-path:inset(0 100% 0 0);transition:clip-path 1.1s cubic-bezier(.7,0,.2,1) .9s}
html.js.ready .ticker{clip-path:inset(0)}

/* подписи колонок: линия прочерчивается, подпись выезжает слева */
.kick::before{content:"";position:absolute;left:0;right:0;top:0;height:3px;background:var(--ink);transform-origin:0 50%}
html.js .kick.rv{opacity:1;transform:none}
html.js .kick.rv::before{transform:scaleX(0);transition:transform 1s cubic-bezier(.7,0,.2,1) var(--d,0s)}
html.js .kick.rv>*{opacity:0;transform:translateX(-16px);transition:opacity .6s ease calc(var(--d,0s) + .3s),transform .9s var(--ease) calc(var(--d,0s) + .3s)}
html.js .kick.rv.in::before,html.js .kick.rv.in>*{opacity:1;transform:none}

/* топ новостей: миниатюра открывается шторкой, заголовок поднимается */
html.js .nws .rv{opacity:1;transform:none}
html.js .nws .rv:not(.in) img,html.js .nws .rv:not(.in) .nw-ph{opacity:0}
html.js .nws .rv.in img,html.js .nws .rv.in .nw-ph{animation:flash 1s ease-out var(--d,0s) backwards}
@keyframes flash{0%{opacity:0;transform:scale(1.1);filter:none}
  7%{opacity:1;filter:brightness(5) saturate(0);box-shadow:0 0 26px 10px rgba(255,255,255,.95)}
  30%{filter:brightness(1.7) saturate(.5);box-shadow:0 0 0 0 rgba(255,255,255,0)}100%{opacity:1;transform:none;filter:none}}
html.js .nws .rv>a>span:last-child{opacity:0;transform:translateY(12px);transition:opacity .7s ease calc(var(--d,0s) + .2s),transform .9s var(--ease) calc(var(--d,0s) + .2s)}
html.js .nws .rv.in>a>span:last-child{opacity:1;transform:none}

/* видеожурнал: экран раскрывается от центра, кнопка «пружинит», ролики въезжают справа */
html.js .player.rv{opacity:1;transform:none;background-color:transparent}
html.js .player.rv.in{background-color:#000;transition:background-color 0s linear calc(var(--d,0s) + 1.25s)}
html.js .player.rv .ph{clip-path:inset(0 50% 0 50%);transition:clip-path 1.25s cubic-bezier(.7,0,.2,1) var(--d,0s)}
html.js .player.rv.in .ph{clip-path:inset(0)}
html.js .player.rv:not(.in) .pb{opacity:0}
html.js .player.rv.in .pb{animation:pop .8s cubic-bezier(.3,1.6,.5,1) calc(var(--d,0s) + 1s) backwards}
html.js .strip.rv{opacity:1;transform:none}
html.js .strip.rv .st li>a{opacity:0;transform:translateX(48px);transition:opacity .7s ease,transform 1s var(--ease);
  transition-delay:calc(var(--d,0s) + .25s + var(--n,0) * 90ms)}
html.js .strip.rv.in .st li>a{opacity:1;transform:none}

/* реклама ИИ-трансформации: ролик поднимается снизу, текст — следом */
html.js .ad.rv{opacity:1;transform:none;background-color:transparent;transition:background-color .6s ease var(--d,0s)}
html.js .ad.rv.in{background-color:#060606}
html.js .ad.rv .ad-m{clip-path:inset(100% 0 0 0);transition:clip-path 1.1s cubic-bezier(.7,0,.2,1) var(--d,0s)}
html.js .ad.rv.in .ad-m{clip-path:inset(0)}
html.js .ad.rv .ad-b>:not(.pill){opacity:0;transform:translateY(16px);transition:opacity .7s ease,transform .9s var(--ease)}
html.js .ad.rv .ad-b>:nth-child(1){transition-delay:calc(var(--d,0s) + .55s)}
html.js .ad.rv .ad-b>:nth-child(2){transition-delay:calc(var(--d,0s) + .65s)}
html.js .ad.rv .ad-b>:nth-child(3){transition-delay:calc(var(--d,0s) + .75s)}
html.js .ad.rv.in .ad-b>:not(.pill){opacity:1;transform:none}
html.js .ad.rv:not(.in) .pill{opacity:0}
html.js .ad.rv.in .pill{animation:rise .8s var(--ease) calc(var(--d,0s) + .85s) backwards}

/* оглавление выпуска: пункты выезжают по очереди */

/* шапки разделов: двойная линейка прочерчивается навстречу, слова поднимаются из-под строки */
.sh::before,.sh::after{content:"";position:absolute;left:0;right:0;background:var(--ink)}
.sh::before{top:0;height:4px;transform-origin:0 50%}
.sh::after{top:7px;height:1px;transform-origin:100% 50%}
.sh-t .w{display:inline-block;overflow:hidden;vertical-align:top;padding:.08em 0 .16em;margin:-.08em 0 -.16em}
.sh-t .w>span{display:inline-block}
html.js .sh.rv{opacity:1;transform:none}
html.js .sh.rv::before,html.js .sh.rv::after{transform:scaleX(0);transition:transform 1.1s cubic-bezier(.7,0,.2,1)}
html.js .sh.rv::after{transition-delay:.12s}
html.js .sh.rv .sh-t .w>span{transform:translateY(112%) rotate(5deg);transform-origin:0 100%;
  transition:transform 1.05s cubic-bezier(.2,.9,.2,1) calc(.25s + var(--w,0) * 90ms)}
html.js .sh.rv .sh-ic{opacity:0;transform:rotate(-90deg) scale(.4);transition:opacity .5s ease .2s,transform .9s cubic-bezier(.3,1.4,.5,1) .2s}
html.js .sh.rv .sh-by{opacity:0;transform:translateY(12px);transition:opacity .7s ease .5s,transform .9s var(--ease) .5s}
html.js .sh.rv.in::before,html.js .sh.rv.in::after,html.js .sh.rv.in .sh-t .w>span,html.js .sh.rv.in .sh-ic,html.js .sh.rv.in .sh-by{opacity:1;transform:none}

/* авторский канал: фото растекается из угла, буквица падает каплей, лента въезжает справа */
html.js .au-lead.rv{opacity:1;transform:none}
html.js .au-lead.rv .media{clip-path:circle(0% at 0 0);transition:clip-path 1.7s cubic-bezier(.65,0,.25,1) var(--d,0s)}
html.js .au-lead.rv.in .media{clip-path:circle(142% at 0 0)}
html.js .au-lead.rv:not(.in) .au-lt,html.js .au-lead.rv:not(.in) .au-tx,html.js .au-i.rv:not(.in) .au-it{opacity:0}
.tw-h{color:transparent}
.tw-c{display:inline-block;width:0;height:1em;position:relative}
.tw-c::after{content:"";position:absolute;left:1px;bottom:-.2em;height:1.12em;width:max(2px,.08em);background:currentColor;animation:caret .7s steps(1) infinite}
@keyframes caret{50%{opacity:0}}
html.js .au-lead.rv .dc{opacity:0;transform:translateY(-40%) scale(1.9) rotate(-10deg);filter:blur(8px);transform-origin:50% 100%;
  transition:opacity .5s ease calc(var(--d,0s) + var(--dc,1s)),transform 1s cubic-bezier(.25,1.4,.45,1) calc(var(--d,0s) + var(--dc,1s)),filter .8s ease calc(var(--d,0s) + var(--dc,1s))}
html.js .au-lead.rv.in .dc{opacity:1;transform:none;filter:none}
html.js .au-lead.rv:not(.in) .cta{opacity:0}
html.js .au-lead.rv.in .cta{animation:rise .8s var(--ease) calc(var(--d,0s) + var(--dc,1s) + .4s) backwards}
html.js .au-i.rv{opacity:1;transform:none}
html.js .au-i.rv .media,html.js .au-i.rv .au-ph{clip-path:inset(0 0 0 100%);transition:clip-path 1s cubic-bezier(.7,0,.2,1) var(--d,0s)}
html.js .au-i.rv.in .media,html.js .au-i.rv.in .au-ph{clip-path:inset(0)}

/* лаборатория: рамка-видоискатель наводит фокус, салатовый лазер выжигает кадр сверху вниз —
   за лучом тянется светящийся шлейф, кадр проявляется зелёным, как в приборе ночного видения, и «остывает» */
.lb-f,.lb-c{--laser:#9dff1e}
.xh::after{content:"";position:absolute;left:9px;right:9px;top:9px;height:2px;z-index:2;pointer-events:none;opacity:0;border-radius:2px;
  background:linear-gradient(90deg,transparent,var(--laser) 8%,#f1ffd6 50%,var(--laser) 92%,transparent);
  box-shadow:0 0 6px 1px rgba(157,255,30,1),0 0 22px 6px rgba(130,255,0,.6),0 0 60px 16px rgba(130,255,0,.25)}
.xh .media::after{content:"";position:absolute;inset:0;z-index:2;pointer-events:none;opacity:0;transform:translateY(-100%);
  background:linear-gradient(to bottom,transparent calc(100% - 140px),rgba(130,255,0,.14) calc(100% - 70px),rgba(170,255,60,.55) calc(100% - 8px),#f1ffd6)}
@keyframes burn{from{transform:translateY(-100%)}to{transform:none}}
@keyframes burnoff{from{opacity:1}to{opacity:0}}
@keyframes xhflash{0%,55%{color:var(--laser);filter:drop-shadow(0 0 4px rgba(157,255,30,.95))}100%{color:var(--c);filter:none}}
html.js .lb-f.rv,html.js .lb-c.rv{opacity:1;transform:none}
html.js .lb-f.rv .xh::before,html.js .lb-c.rv .xh::before{opacity:0;transform:scale(1.16);
  transition:opacity .45s ease var(--d,0s),transform 1s cubic-bezier(.2,.9,.2,1) var(--d,0s)}
html.js .lb-f.rv.in .xh::before,html.js .lb-c.rv.in .xh::before{opacity:1;transform:none;animation:xhflash 1.9s ease calc(var(--d,0s) + .35s) backwards}
html.js .lb-f.rv .media,html.js .lb-c.rv .media{clip-path:inset(0 0 100% 0);transition:clip-path 1.3s cubic-bezier(.6,0,.35,1) calc(var(--d,0s) + .35s)}
html.js .lb-f.rv.in .media,html.js .lb-c.rv.in .media{clip-path:inset(0)}
html.js .lb-f.rv.in .xh::after,html.js .lb-c.rv.in .xh::after{animation:scan 1.3s cubic-bezier(.6,0,.35,1) calc(var(--d,0s) + .35s) both}
html.js .lb-f.rv.in .xh .media::after,html.js .lb-c.rv.in .xh .media::after{
  animation:burn 1.3s cubic-bezier(.6,0,.35,1) calc(var(--d,0s) + .35s) both,burnoff .6s ease calc(var(--d,0s) + 1.55s) both}
.nvc{position:absolute;inset:0;z-index:1;pointer-events:none;display:none}
.nvc img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:grayscale(1) sepia(1) hue-rotate(48deg) saturate(5) brightness(1.08) contrast(1.15)}
html.js .nvc{display:block}
html.js .lb-f.rv.in .nvc,html.js .lb-c.rv.in .nvc{animation:nvfade 1.4s ease-out calc(var(--d,0s) + 1.6s) both}
@keyframes nvfade{from{opacity:1}to{opacity:0}}
html.js .lb-f.rv .lb-ft,html.js .lb-c.rv .lb-t{opacity:0;transition:opacity .25s linear calc(var(--d,0s) + .5s)}
html.js .lb-f.rv.in .lb-ft,html.js .lb-c.rv.in .lb-t{opacity:1}
.scr{color:#4fb800;text-shadow:0 0 10px rgba(130,255,0,.55)}
html[data-theme="dark"] .scr{color:var(--laser,#9dff1e)}
.lb-p{position:relative}
.lb-p::after{content:"";position:absolute;left:0;right:0;top:-1.7em;height:1.7em;pointer-events:none;opacity:0;
  background:linear-gradient(rgba(157,255,30,0),rgba(157,255,30,.32) 65%,rgba(157,255,30,.85) 96%,rgba(157,255,30,0))}
html.js .lb-f.rv .lb-p,html.js .lb-c.rv .lb-p{clip-path:inset(0 -8px 100% -8px);transition:clip-path 1.1s cubic-bezier(.5,0,.3,1)}
html.js .lb-f.rv.in .lb-p,html.js .lb-c.rv.in .lb-p{clip-path:inset(-2.5em -8px -4px -8px)}
html.js .lb-f.rv.in .lb-p::after,html.js .lb-c.rv.in .lb-p::after{animation:scanp 1.1s cubic-bezier(.5,0,.3,1) both}
html.js .lb-f.rv.in .lb-p:nth-of-type(1),html.js .lb-c.rv.in .lb-p:nth-of-type(1){transition-delay:calc(var(--d,0s) + 1s)}
html.js .lb-f.rv.in .lb-p:nth-of-type(2),html.js .lb-c.rv.in .lb-p:nth-of-type(2){transition-delay:calc(var(--d,0s) + 1.6s)}
html.js .lb-f.rv.in .lb-p:nth-of-type(n+3),html.js .lb-c.rv.in .lb-p:nth-of-type(n+3){transition-delay:calc(var(--d,0s) + 2.2s)}
html.js .lb-f.rv.in .lb-p:nth-of-type(1)::after,html.js .lb-c.rv.in .lb-p:nth-of-type(1)::after{animation-delay:calc(var(--d,0s) + 1s)}
html.js .lb-f.rv.in .lb-p:nth-of-type(2)::after,html.js .lb-c.rv.in .lb-p:nth-of-type(2)::after{animation-delay:calc(var(--d,0s) + 1.6s)}
html.js .lb-f.rv.in .lb-p:nth-of-type(n+3)::after,html.js .lb-c.rv.in .lb-p:nth-of-type(n+3)::after{animation-delay:calc(var(--d,0s) + 2.2s)}
@keyframes scanp{0%{top:-1.7em;opacity:1}92%{opacity:1}100%{top:calc(100% - 1.7em);opacity:0}}
html.js .lb-f.rv:not(.in) .cta,html.js .lb-c.rv:not(.in) .cta{opacity:0}
html.js .lb-f.rv.in .cta,html.js .lb-c.rv.in .cta{animation:rise .7s var(--ease) calc(var(--d,0s) + 1s) backwards}

/* академия — «набросок → цвет»: уроки раздаются на стол, как учебные карточки; картинка сначала — карандашный
   набросок (без цвета), потом цвет заливает её по диагонали за жёлтой линией маркера; заголовок проходит маркер,
   текст «записывается» сверху вниз. Только transform, opacity и clip-path — без тяжёлых эффектов */
:root{--mark:rgba(255,204,0,.55)}
html[data-theme="dark"]{--mark:rgba(255,204,0,.32)}
html.js .ac-f.rv,html.js .ac-i.rv{opacity:1;transform:none}
html.js .ac-f.rv .media,html.js .ac-i.rv .media{clip-path:none;transition:none}
html.js .ac-f.rv:not(.in),html.js .ac-i.rv:not(.in) .pg{opacity:0}
html.js .ac-i.rv.in .pg{animation:deal .95s cubic-bezier(.2,.9,.25,1.06) var(--d,0s) both}
html.js .ac-f.rv.in{animation:dealwide 1s cubic-bezier(.2,.9,.25,1.04) var(--d,0s) both}
@keyframes deal{0%{opacity:0;transform:translate(-26px,70px) rotate(-7deg) scale(.92)}45%{opacity:1}100%{opacity:1;transform:none}}
@keyframes dealwide{0%{opacity:0;transform:translateY(60px) rotate(-1.5deg) scale(.97)}45%{opacity:1}100%{opacity:1;transform:none}}
/* картинка: карандашный набросок без цвета (копия картинки в окне .sk) уезжает вправо косым краем —
   цвет заливает картинку, по краю идёт линия маркера. Окно и копия сдвигаются навстречу друг другу,
   поэтому копия стоит на месте; анимируется только transform — это делает видеокарта, без подтормаживаний */
.sk{position:absolute;top:0;bottom:0;left:-40%;right:-40%;z-index:2;overflow:hidden;pointer-events:none;
  transform-origin:0 50%;transform:translateX(0) skewX(-20deg);will-change:transform}
.sk img{position:absolute;top:0;left:22.2222%;width:55.5556%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.08) brightness(1.05);
  transform-origin:-40% 50%;transform:skewX(20deg) translateX(0);will-change:transform;transition:none}
.sk::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;z-index:1;background:#ffcc00;box-shadow:0 0 14px 4px rgba(255,204,0,.6)}
html.js .ac-f.rv.in .sk{animation:skw 1.35s cubic-bezier(.65,0,.3,1) calc(var(--d,0s) + .55s) both}
html.js .ac-f.rv.in .sk img,html.js .ac-i.rv.in .sk img{animation:ski 1.35s cubic-bezier(.65,0,.3,1) calc(var(--d,0s) + .55s) both}
html.js .ac-i.rv.in .sk{animation:skw 1.35s cubic-bezier(.65,0,.3,1) calc(var(--d,0s) + .55s) both}
@keyframes skw{0%{transform:translateX(0) skewX(-20deg)}100%{transform:translateX(89%) skewX(-20deg)}}
@keyframes ski{0%{transform:skewX(20deg) translateX(0)}100%{transform:skewX(20deg) translateX(-160%)}}
html.js .sk{display:block}
.sk{display:none}
/* заголовок — маркером, строка за строкой; текст «записывается» сверху вниз */
.ac-f .hl,.ac-i .hl{background:linear-gradient(var(--mark),var(--mark)) 0 88%/0 38% no-repeat}
html.js .ac-f.rv .ac-ft,html.js .ac-i.rv .ac-t{opacity:0;transform:translateY(14px);transition:opacity .6s ease,transform .8s var(--ease)}
html.js .ac-f.rv.in .ac-ft,html.js .ac-i.rv.in .ac-t{opacity:1;transform:none;transition-delay:calc(var(--d,0s) + .5s)}
html.js .ac-f.rv.in .hl,html.js .ac-i.rv.in .hl{animation:hl 2.2s cubic-bezier(.65,0,.35,1) calc(var(--d,0s) + .95s) both}
@keyframes hl{0%{background-size:0 38%}50%,72%{background-size:100% 38%}100%{background-size:100% 0}}
html.js .ac-f.rv .ac-p,html.js .ac-i.rv .ac-p{clip-path:inset(0 0 100% 0);transition:clip-path .9s cubic-bezier(.6,0,.3,1)}
html.js .ac-f.rv.in .ac-p,html.js .ac-i.rv.in .ac-p{clip-path:inset(0 0 -2px 0)}
html.js .ac-f.rv.in .ac-p:nth-of-type(1),html.js .ac-i.rv.in .ac-p:nth-of-type(1){transition-delay:calc(var(--d,0s) + 1s)}
html.js .ac-f.rv.in .ac-p:nth-of-type(2),html.js .ac-i.rv.in .ac-p:nth-of-type(2){transition-delay:calc(var(--d,0s) + 1.25s)}
html.js .ac-f.rv.in .ac-p:nth-of-type(3),html.js .ac-i.rv.in .ac-p:nth-of-type(3){transition-delay:calc(var(--d,0s) + 1.5s)}
html.js .ac-f.rv.in .ac-p:nth-of-type(n+4),html.js .ac-i.rv.in .ac-p:nth-of-type(n+4){transition-delay:calc(var(--d,0s) + 1.75s)}
html.js .ac-f.rv:not(.in) .cta{opacity:0}
html.js .ac-f.rv.in .cta{animation:rise .7s var(--ease) calc(var(--d,0s) + 1.6s) backwards}
html.js .ac-i.rv:not(.in) .cta{opacity:0}
html.js .ac-i.rv.in .cta{animation:rise .7s var(--ease) calc(var(--d,0s) + 1.5s) backwards}
.ac-i::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:var(--ink);transform:scaleX(0);transform-origin:0 50%;opacity:0;pointer-events:none}
html.js .ac-i.rv.in::after{animation:prog 1.6s cubic-bezier(.6,0,.3,1) calc(var(--d,0s) + .2s)}

/* Нейроний: полоса открывается от центра, ролик «приближается», текст — следом */
.band .cv{display:none}
html.js .band .cv{display:block;position:absolute;left:0;right:0;height:50.5%;z-index:3;background:var(--bg);pointer-events:none;
  transition:transform 1.3s cubic-bezier(.7,0,.2,1)}
html.js .band .cv-t{top:0}
html.js .band .cv-b{bottom:0}
html.js .band.rv{opacity:1;transform:none}
html.js .band.rv.in .cv-t{transform:translateY(-101%)}
html.js .band.rv.in .cv-b{transform:translateY(101%)}
html.js .band-m.rv{opacity:0;transform:scale(1.12);transition:opacity .9s ease calc(var(--d,0s) + .5s),transform 1.6s var(--ease) calc(var(--d,0s) + .5s)}
html.js .band-m.rv.in{opacity:1;transform:none}
html.js .band-b.rv{opacity:1;transform:none}
html.js .band-b.rv>:not(.pill){opacity:0;transform:translateY(24px);transition:opacity .8s ease,transform 1.1s var(--ease)}
html.js .band-b.rv>:nth-child(1){transition-delay:calc(var(--d,0s) + .7s)}
html.js .band-b.rv>:nth-child(2){transition-delay:calc(var(--d,0s) + .82s)}
html.js .band-b.rv>:nth-child(3){transition-delay:calc(var(--d,0s) + .94s)}
html.js .band-b.rv.in>:not(.pill){opacity:1;transform:none}
html.js .band-b.rv:not(.in) .pill{opacity:0}
html.js .band-b.rv.in .pill{animation:rise .8s var(--ease) calc(var(--d,0s) + 1.1s) backwards}

/* подвал: буквы съезжаются сверху и снизу */
.ft-mark span:nth-child(odd){--s:-1}
html.js .ft-mark.rv{opacity:1;transform:none}
html.js .ft-mark.rv span{opacity:0;transform:translateY(calc(var(--s,1) * 55%)) scale(.9);
  transition:opacity .8s ease calc(var(--i) * 80ms),transform 1.3s cubic-bezier(.2,.9,.2,1) calc(var(--i) * 80ms)}
html.js .ft-mark.rv.in span{opacity:1;transform:none}

/* кнопки: по наведению пробегает блик */
.pill::after{content:"";position:absolute;top:-20%;bottom:-20%;left:-75%;width:45%;z-index:-1;pointer-events:none;
  background:linear-gradient(100deg,transparent,rgba(139,92,246,.28),rgba(249,115,22,.28),transparent);transform:skewX(-18deg);transition:left .8s var(--ease)}
.pill:hover::after{left:130%}

/* адаптивность */
@media (max-width:1180px){
  .spread{grid-template-columns:minmax(0,8fr) minmax(0,4fr)}
  .spread>.col-lead{order:1;padding-left:0;border-left:0}
  .spread>.col-news{order:2;padding:0 0 0 var(--colgap);border-left:1px solid var(--line)}
  .rail{order:3;grid-column:1/-1;display:block;border-left:0!important;border-top:1px solid var(--line);margin-top:28px;padding:28px 0 0!important}
  .player{width:100%;min-width:0}
  .lp-m{max-height:none}
  .lb-g,.ac-l{grid-template-columns:repeat(2,minmax(0,1fr))}
  .lb-c:nth-child(n)::before,.ac-i:nth-child(n)::before{left:calc(var(--cg) / -2);right:calc(var(--cg) / -2);border-left:1px solid var(--line)}
  .lb-c:nth-child(2n+1)::before,.ac-i:nth-child(2n+1)::before{left:0;border-left:0}
  .lb-c:nth-child(2n)::before,.ac-i:nth-child(2n)::before{right:0}
  .ad{display:grid;grid-template-columns:min(340px,45%) minmax(0,1fr);align-items:center}
  .ad-b{padding:24px clamp(22px,4vw,56px)}
  .ad .pill{display:inline-flex;width:auto;white-space:nowrap;padding:13px 22px}
}
@media (max-width:860px){
  :root{--top:56px}
  .top-in{gap:14px}
  .lang{font-size:11px;gap:6px}
  .mk{width:26px;height:26px;font-size:12px}
  /* разделы — ровно по центру шапки; если не влезают, листаются вбок, а правый край гаснет */
  .top-in{display:grid;grid-template-columns:minmax(max-content,1fr) minmax(0,auto) minmax(max-content,1fr)}
  .brand{grid-column:1;justify-self:start}
  .nav{grid-column:2;margin:0;justify-self:center;max-width:100%}
  .nav.ovf{justify-self:stretch;-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent)}
  .tools{grid-column:3;justify-self:end}
  .nav a{font-size:10px}
  .iss{font-size:10px;letter-spacing:.14em}
  .iss span:nth-child(2){display:none}
  .spread{grid-template-columns:1fr;row-gap:36px}
  .spread>*{padding:0!important;border-left:0!important}
  /* на телефоне друг за другом: топ новостей → видеожурнал → реклама */
  .rail{display:contents}
  .spread>.col-news{order:2}
  .spread>.col-lead{order:3}
  .spread>.rail>.ad{order:4}
  .st{grid-auto-columns:44%}
  .au,.lb-f,.ac-f,.band-in{grid-template-columns:1fr}
  .cols>*{padding:0!important;border-left:0!important}
  .au-side{margin-top:28px;border-top:1px solid var(--line);padding-top:20px!important}
  .au-i{grid-template-columns:112px minmax(0,1fr);gap:14px}
  .lb-g,.ac-l{grid-template-columns:1fr}
  .lb-c:nth-child(n)::before,.ac-i:nth-child(n)::before{left:0;right:0;border-left:0}
  .sh-by span{display:none}
  .ft-row{grid-template-columns:46px minmax(0,1fr) 46px;column-gap:12px;text-align:center}
  .ft-row .soc{grid-column:1/-1;justify-self:center}
  .ft-row .made{grid-column:2;justify-self:center}
  .ft-row .up{grid-column:3;justify-self:end}
  .soc{justify-content:center}
}
@media (max-width:560px){
  .ad{display:block}
  .ad-b{padding:16px 18px 20px}
  .ad .pill{display:flex;width:100%;padding:13px 14px}
}
@media (max-width:480px){
  .nav{display:none}
  .tools{margin-left:auto}
  .st{grid-auto-columns:66%}
  .st-b{display:none}
  .au-tx p{font-size:17px}
}
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{animation:none!important;transition:none!important}
  html.js .rv,html.js .mast span,html.js .rule{opacity:1;transform:none}
  html.js .rv .media{clip-path:none}
}
"""

JS = r"""
(function(){
var box=document.getElementById('arch'),raw=document.getElementById('arch-data');
if(!box||!raw)return;
var A;try{A=JSON.parse(raw.textContent)}catch(e){return}
var btns=[].slice.call(document.querySelectorAll('.arch-btn')),list=box.querySelector('.arch-l'),tabs=box.querySelector('.arch-y'),
  cur=A.current,year=+cur.slice(0,4),opener=null,fetched=false,y0=0;
function el(tag,cls,txt){var e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e}
function years(){var s={};A.issues.forEach(function(x){s[x.year]=1});
  return Object.keys(s).map(Number).sort(function(a,b){return b-a})}
function draw(){
  tabs.innerHTML='';years().forEach(function(y){var b=el('button',null,String(y));b.type='button';b.setAttribute('role','tab');
    b.setAttribute('aria-selected',y===year?'true':'false');b.addEventListener('click',function(e){e.stopPropagation();year=y;draw()});tabs.appendChild(b)});
  list.innerHTML='';
  A.issues.filter(function(x){return x.year===year}).forEach(function(x){
    var me=x.date===cur,li=el('li'),a=el(x.url||me?'a':'div','arch-i');
    if(a.tagName==='A'){a.href=me?'#top':x.url;if(me)a.setAttribute('aria-current','page')}
    a.appendChild(el('span','arch-n',A.t.issue.replace('{n}',x.n)));a.appendChild(el('span','arch-d',x.week));
    a.appendChild(me?el('span','arch-tag',A.t.you):el('span','arch-go','→'));
    li.appendChild(a);list.appendChild(li)})}
function place(b){var r=b.getBoundingClientRect(),w=Math.min(420,innerWidth-24);box.style.width=w+'px';
  box.style.top=Math.round(r.bottom+10)+'px';box.style.left=Math.round(Math.min(Math.max(12,r.right-w),innerWidth-w-12))+'px';
  box.style.maxHeight=Math.max(240,innerHeight-r.bottom-24)+'px'}
function refresh(){if(fetched||!A.src||!/^https?:$/.test(location.protocol))return;fetched=true;
  fetch(A.src,{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).then(function(j){var l=j&&j[A.lang];if(!l||!l.length)return;
    var mine=A.issues.filter(function(x){return x.date===cur})[0];if(mine&&!l.some(function(x){return x.date===cur}))l.push(mine);
    A.issues=l.slice().sort(function(a,b){return a.date<b.date?1:-1});if(!box.hidden)draw()}).catch(function(){})}
function open(b){opener=b;y0=scrollY;year=+cur.slice(0,4);draw();place(b);box.hidden=false;
  requestAnimationFrame(function(){box.classList.add('open')});
  btns.forEach(function(x){x.setAttribute('aria-expanded',x===b?'true':'false')});
  var f=box.querySelector('[aria-current]')||box.querySelector('a');if(f)f.focus({preventScroll:true});refresh()}
function close(back){if(box.hidden)return;box.classList.remove('open');btns.forEach(function(x){x.setAttribute('aria-expanded','false')});
  setTimeout(function(){if(!box.classList.contains('open'))box.hidden=true},200);if(back&&opener)opener.focus({preventScroll:true})}
btns.forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();if(!box.hidden&&opener===b)close();else open(b)})});
box.querySelector('.arch-x').addEventListener('click',function(){close(true)});
list.addEventListener('click',function(e){if(e.target.closest('a'))close()});
document.addEventListener('click',function(e){if(!box.hidden&&!box.contains(e.target))close()});
document.addEventListener('keydown',function(e){if(e.key==='Escape')close(true)});
addEventListener('scroll',function(){if(!box.hidden&&Math.abs(scrollY-y0)>80)close()},{passive:true});
addEventListener('resize',function(){close()});
})();
(function(){
var d=document.documentElement,reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
// разделы в шапке не влезают — гасим правый край, чтобы было видно, что их можно листать
var nv=document.querySelector('.nav');if(nv){var ovf=function(){nv.classList.remove('ovf');nv.classList.toggle('ovf',nv.scrollWidth>nv.clientWidth+1)};
  ovf();addEventListener('resize',ovf);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(ovf)}
var tb=document.getElementById('theme');
function lab(){var l=tb.getAttribute(d.getAttribute('data-theme')==='dark'?'data-light':'data-dark');tb.setAttribute('aria-label',l);tb.title=l;}
if(tb){lab();tb.addEventListener('click',function(){var dark=d.getAttribute('data-theme')!=='dark';
  if(dark)d.setAttribute('data-theme','dark');else d.removeAttribute('data-theme');try{localStorage.setItem('theme',dark?'dark':'light')}catch(e){}lab();});}
var io=null,ioBand=null;
function startIO(){if(!io)return;document.querySelectorAll('.rv').forEach(function(el){(el.classList.contains('band')?ioBand:io).observe(el)})}
function go(){d.classList.add('ready');setTimeout(startIO,450)}
document.querySelectorAll('.lang a[data-lang]').forEach(function(a){a.addEventListener('click',function(e){
  try{localStorage.setItem('dataist_lang',a.getAttribute('data-lang'))}catch(x){}
  if(window.name==='dataist-bundle'&&window.parent!==window){e.preventDefault();parent.postMessage({dataistLang:a.getAttribute('data-lang')},'*')}})});
// в файле-сборке (страница внутри рамки, адрес blob:) переход по якорю сам не прокручивает — прокручиваем сами
if(window.name==='dataist-bundle')document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var id=a.getAttribute('href').slice(1),t=id?document.getElementById(id):null;e.preventDefault();
  if(t)t.scrollIntoView({behavior:reduce?'auto':'smooth'});else window.scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
if(document.fonts&&document.fonts.ready){var done=false;document.fonts.ready.then(function(){if(!done){done=true;go()}});setTimeout(function(){if(!done){done=true;go()}},900)}else go();
var ticking=false;
function onScroll(){ticking=false;var y=window.scrollY||0;
  if(y<160)document.querySelectorAll('.nav a.on').forEach(function(a){a.classList.remove('on')});}
addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
// ленты карточек со стрелками
document.querySelectorAll('.strip').forEach(function(s){var ol=s.querySelector('.st'),bs=s.querySelectorAll('.st-b');if(!ol||bs.length<2||s.closest('[data-rotate]'))return;
  function upd(){bs[0].disabled=ol.scrollLeft<4;bs[1].disabled=ol.scrollLeft+ol.clientWidth>=ol.scrollWidth-4;}
  bs.forEach(function(b){b.addEventListener('click',function(){ol.scrollBy({left:+b.getAttribute('data-d')*ol.clientWidth,behavior:reduce?'auto':'smooth'})})});
  ol.addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);upd();});
if(!('IntersectionObserver' in window)){d.classList.remove('js');return;}
// текст у каждого раздела появляется по-своему: Лаборатория — заголовок «расшифровывается», Колонка — печатная машинка (остальное — в стилях)
var FX=d.classList.contains('js');   // «уменьшить движение» — текст как есть, без эффектов
var AZ='abcdefghijklmnopqrstuvwxyz',RU='абвгдежзиклмнопрстуфхцчшэюя';
function glyph(c){var lo=c.toLowerCase(),set=RU.indexOf(lo)>=0||lo==='ё'?RU:AZ.indexOf(lo)>=0?AZ:/\d/.test(c)?'0123456789':null;
  if(!set)return c;var g=set[Math.random()*set.length|0];return c!==lo?g.toUpperCase():g}
function html(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
if(FX)[].slice.call(document.querySelectorAll('.lb-f .media,.lb-c .media')).forEach(function(m){var im=m.querySelector('img');if(!im)return;
  var w=document.createElement('span'),c=im.cloneNode();w.className='nvc';w.setAttribute('aria-hidden','true');c.alt='';c.removeAttribute('loading');
  w.appendChild(c);m.appendChild(w)});
if(FX)[].slice.call(document.querySelectorAll('.ac-f .media,.ac-i .media')).forEach(function(m){var im=m.querySelector('img');if(!im)return;
  var w=document.createElement('span'),c=im.cloneNode();w.className='sk';w.setAttribute('aria-hidden','true');c.alt='';c.removeAttribute('loading');
  w.appendChild(c);m.appendChild(w)});
function decode(h,delay,dur){var a=h.querySelector('a')||h,t=a.textContent;a.setAttribute('aria-label',t);
  var draw=function(k){var o='';for(var j=k;j<t.length;j++)o+=glyph(t[j]);a.innerHTML=html(t.slice(0,k))+'<span class="scr" aria-hidden="true">'+html(o)+'</span>'};
  draw(0);setTimeout(function(){var t0=null,last=0;requestAnimationFrame(function step(ts){if(t0===null)t0=ts;var p=Math.min(1,(ts-t0)/dur);
    if(p>=1){a.textContent=t;a.removeAttribute('aria-label');return}
    if(ts-last>40){last=ts;draw(Math.floor(p*p*(3-2*p)*t.length))}requestAnimationFrame(step)})},delay)}
function typer(el,delay,cps){var nodes=[],w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT),n;
  while((n=w.nextNode()))if(n.nodeValue.trim()&&!n.parentNode.closest('.dc'))nodes.push(n);
  var parts=nodes.map(function(n){var v=document.createElement('span'),h=document.createElement('span');h.className='tw-h';h.textContent=n.nodeValue;
      n.parentNode.insertBefore(v,n);n.parentNode.replaceChild(h,n);return {t:h.textContent,v:v,h:h}}),
    total=parts.reduce(function(a,p){return a+p.t.length},0),caret=document.createElement('span');
  caret.className='tw-c';caret.setAttribute('aria-hidden','true');if(!total)return 0;
  setTimeout(function(){var t0=null;parts[0].h.parentNode.insertBefore(caret,parts[0].h);
    requestAnimationFrame(function step(ts){if(t0===null)t0=ts;var k=Math.min(total,Math.floor((ts-t0)*cps/1000)),r=k,placed=false;
      parts.forEach(function(p){var m=Math.max(0,Math.min(p.t.length,r));r-=p.t.length;
        if(p.v.textContent.length!==m){p.v.textContent=p.t.slice(0,m);p.h.textContent=p.t.slice(m)}
        if(!placed&&m<p.t.length){placed=true;if(caret.nextSibling!==p.h)p.h.parentNode.insertBefore(caret,p.h)}});
      if(k<total){requestAnimationFrame(step);return}
      parts.forEach(function(p){p.v.parentNode.replaceChild(document.createTextNode(p.t),p.v);p.h.parentNode.removeChild(p.h)});
      if(caret.parentNode)caret.parentNode.removeChild(caret)})},delay);
  return total/cps*1000}
function textFx(el){if(!FX)return;var dl=(parseFloat(el.style.getPropertyValue('--d'))||0)*1000;
  if(el.matches('.ac-i')){dl*=3;el.style.setProperty('--d',(dl/1000).toFixed(2)+'s')}   // уроки альбома открываются друг за другом
  if(el.matches('.lb-f,.lb-c')){var h=el.querySelector('.lb-ft,.lb-t');if(h)decode(h,dl+500,1000)}
  else if(el.matches('.au-lead')){var t=el.querySelector('.au-lt'),x=el.querySelector('.au-tx'),dt=t?typer(t,dl+450,36):0;
    el.style.setProperty('--dc',((450+dt+150)/1000).toFixed(2)+'s');if(x)typer(x,dl+450+dt+450,Math.max(90,x.textContent.length/2.6))}
  else if(el.matches('.au-i')){var it=el.querySelector('.au-it');if(it)typer(it,dl+250,45)}}
function shown(get){return function(es){var k=0;es.forEach(function(e){if(e.isIntersecting){
  e.target.style.setProperty('--d',Math.min(k++,6)*0.09+'s');e.target.classList.add('in');textFx(e.target);get().unobserve(e.target);}});}}
io=new IntersectionObserver(shown(function(){return io}),{rootMargin:'0px 0px -10% 0px',threshold:0.05});
ioBand=new IntersectionObserver(shown(function(){return ioBand}),{threshold:0.3});
// параллакс: буквы названия уходят вверх с разной скоростью, большие фото чуть «плывут»
if(d.classList.contains('js')){
  var ml=[].slice.call(document.querySelectorAll('.mast span')),sp=[.12,.05,.15,.07,.13,.04,.1],
    px=[].slice.call(document.querySelectorAll('.au-lead .media>img,.lb-f .media>img,.ac-f .media>img')),pt=false;
  px.forEach(function(im){im.style.scale='1.14'});
  var para=function(){pt=false;var vh=innerHeight,y=scrollY||0,f=Math.min(1,innerWidth/1100);
    if(y<vh*1.6)ml.forEach(function(s,i){s.style.translate='0 '+(-y*sp[i%sp.length]*f).toFixed(1)+'px'});
    px.forEach(function(im){var r=im.parentNode.getBoundingClientRect();if(r.bottom<-60||r.top>vh+60)return;
      im.style.translate='0 '+(((r.top+r.height/2)-vh/2)/vh*-7).toFixed(2)+'%'});};
  addEventListener('scroll',function(){if(!pt){pt=true;requestAnimationFrame(para)}},{passive:true});para();
}
var links={};document.querySelectorAll('.nav a').forEach(function(a){links[a.getAttribute('href').slice(1)]=a});
var spy=new IntersectionObserver(function(es){es.forEach(function(e){var a=links[e.target.id];if(a&&e.isIntersecting&&(window.scrollY||0)>=160){
  for(var k in links)links[k].classList.remove('on');a.classList.add('on');
  if(a.parentNode.scrollWidth>a.parentNode.clientWidth)a.parentNode.scrollTo({left:a.offsetLeft-24,behavior:reduce?'auto':'smooth'});}});},
  {rootMargin:'-40% 0px -55% 0px'});
document.querySelectorAll('[data-spy]').forEach(function(s){spy.observe(s)});
var vs=document.querySelectorAll('video.ad-video');
if(reduce)vs.forEach(function(v){v.removeAttribute('autoplay');v.pause();v.load()});   /* load: вместо пустого первого кадра — обложка */
else{var seen=[];var vo=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;
  if(e.isIntersecting){if(seen.indexOf(v)<0){seen.push(v);try{v.currentTime=0}catch(x){}}var p=v.play();if(p&&p.catch)p.catch(function(){});}
  else v.pause();});},{threshold:0.35});vs.forEach(function(v){vo.observe(v)});}
// видеожурнал: ролики сами сменяют друг друга, снизу видно, какой дальше; стрелки и клик по ленте — листать
var vid=document.querySelector('.vid[data-rotate]')||document.querySelector('.vid');
var player=vid&&vid.querySelector('.player');
if(player){
  var ph=player.querySelector('.ph'),embed=player.getAttribute('data-embed')==='1',ol=vid.querySelector('.st'),
    items=[].slice.call(vid.querySelectorAll('.st li')),vlinks=items.map(function(li){return li.querySelector('a')}),
    nows=[].slice.call(vid.querySelectorAll('.now-i')),n=vlinks.length,cur=0,playing=false,hover=false,vis=false,
    el=0,last=0,raf=0,DUR=6500,auto=!reduce&&vid.hasAttribute('data-rotate')&&n>1;
  vid.classList.toggle('rot',auto);
  var running=function(){return auto&&!playing&&!hover&&vis&&!document.hidden};
  var cover=function(i){var im=vlinks[i]&&vlinks[i].querySelector('img');return im?im.getAttribute('src'):''};
  var swapCover=function(i){var old=ph&&ph.querySelector('img:last-of-type'),src=cover(i);if(!old||!src||old.getAttribute('src')===src)return;
    if(reduce){old.src=src;return}
    var olds=[].slice.call(ph.querySelectorAll('img')),im=new Image();im.alt='';im.className='in';im.decoding='async';im.src=src;
    ph.insertBefore(im,ph.querySelector('.pb'));
    requestAnimationFrame(function(){requestAnimationFrame(function(){im.classList.remove('in')})});
    setTimeout(function(){olds.forEach(function(x){if(x.parentNode)x.parentNode.removeChild(x)})},1000)};
  var stripTo=function(i){if(!ol||!items[i])return;var x=items[i].getBoundingClientRect().left-ol.getBoundingClientRect().left+ol.scrollLeft;
    ol.scrollTo({left:Math.max(0,Math.min(x,ol.scrollWidth-ol.clientWidth)),behavior:reduce?'auto':'smooth'})};
  var play=function(i){var a=vlinks[i];if(!a)return;playing=true;vid.classList.add('playing');
    var f=document.createElement('iframe');
    f.src='https://www.youtube.com/embed/'+a.getAttribute('data-id')+'?autoplay=1&rel=0&modestbranding=1&playsinline=1';f.title=a.getAttribute('data-title')||'';
    f.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    f.referrerPolicy='strict-origin-when-cross-origin';f.allowFullscreen=true;
    [].slice.call(player.querySelectorAll('iframe')).forEach(function(x){x.parentNode.removeChild(x)});player.appendChild(f)};
  var show=function(i,keepStrip){if(!n)return;cur=(i+n)%n;var a=vlinks[cur];
    items.forEach(function(li,k){li.classList.toggle('on',k===cur);li.classList.toggle('nx',auto&&k===(cur+1)%n)});
    nows.forEach(function(x,k){x.classList.toggle('on',k===cur);if(k===cur)x.removeAttribute('aria-hidden');else x.setAttribute('aria-hidden','true')});
    if(ph){ph.setAttribute('aria-label',(ph.getAttribute('data-label')||'')+': '+a.getAttribute('data-title'));
      if(embed)ph.setAttribute('data-id',a.getAttribute('data-id'));else ph.href=a.getAttribute('data-url')}
    if(playing&&embed)play(cur);else swapCover(cur);
    if(!keepStrip)stripTo(cur);
    el=0;vid.style.setProperty('--p',0)};
  var tick=function(t){if(!running()){raf=0;return}var dt=last?Math.min(t-last,100):0;last=t;el+=dt;
    if(el>=DUR)show(cur+1);else vid.style.setProperty('--p',(el/DUR).toFixed(4));raf=requestAnimationFrame(tick)};
  var sync=function(){vid.classList.toggle('held',!running());if(running()&&!raf){last=0;raf=requestAnimationFrame(tick)}};
  if(ph&&embed)player.addEventListener('click',function(e){if(!e.target.closest('.ph'))return;e.preventDefault();play(cur);sync()});
  vlinks.forEach(function(a,k){a.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();
    if(embed){playing=true;vid.classList.add('playing')}show(k,true);sync();
    var r=player.getBoundingClientRect();if(r.top<60||r.bottom>innerHeight)player.scrollIntoView({behavior:reduce?'auto':'smooth',block:'center'})})});
  [].slice.call(vid.querySelectorAll('.st-b')).forEach(function(b){b.disabled=false;
    b.addEventListener('click',function(){show(cur+(+b.getAttribute('data-d')));sync()})});
  if(window.matchMedia&&matchMedia('(hover: hover) and (pointer: fine)').matches){
    vid.addEventListener('mouseenter',function(){hover=true;sync()});vid.addEventListener('mouseleave',function(){hover=false;sync()})}
  document.addEventListener('visibilitychange',sync);
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;sync()},{threshold:.5}).observe(player);
  else vis=true;
  if(n)show(0,true);sync();
}
})();
"""


def render(ctx):
    lang, mt = ctx["lang"], MT[ctx["lang"]]
    secs = ctx["sections"]
    by = {s["key"]: s for s in secs}
    lead = "video" if "video" in by else ("author" if "author" in by else None)

    nav = "".join(f'<a href="#{s["key"]}">{esc(mt["nav"][s["key"]])}</a>' for s in secs)
    letters = "".join(f'<span style="--i:{i}" aria-hidden="true">{esc(c)}</span>' for i, c in enumerate(ctx["brand"]))
    foot_letters = "".join(f'<span style="--i:{i}">{esc(c)}</span>' for i, c in enumerate(ctx["brand"]))
    issue = mt["issue"].format(n=ctx["n"])
    arch, arch_box = ctx.get("archive"), ""
    btn = 'type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="arch"'
    if arch:
        data = dict(arch, lang=lang, t={"issue": mt["issue_short"], "you": mt["you"]})
        blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")   # «</script>» внутри данных не закроет тег
        arch_box = (f'<div class="arch" id="arch" role="dialog" aria-label="{esc(mt["archive"])}" hidden>'
                    f'<div class="arch-h"><b>{esc(mt["archive"])}</b>'
                    f'<button type="button" class="arch-x" aria-label="{esc(mt["close"])}">{CROSS}</button>'
                    f'<div class="arch-y" role="tablist"></div></div><ol class="arch-l"></ol></div>\n'
                    f'<script type="application/json" id="arch-data">'
                    f'{blob}</script>')
        iss_date = (f'<button class="arch-btn" {btn} title="{esc(mt["archive"])}">{esc(ctx["date_range"])}{CHEV}</button>')
    else:
        iss_date = f'<span>{esc(ctx["date_range"])}</span>'

    news = ctx.get("news") or {}
    tick = "".join(f'<a {ext(x["url"])} tabindex="-1">{esc(x["title"])}</a><b>●</b>' for x in news.get("items", []))
    ticker = (f'<div class="ticker" aria-hidden="true"><div class="tk"><span>{tick}</span><span>{tick}</span></div></div>'
              if tick else "")

    # первая полоса: новости | видеожурнал (или главный материал) | реклама
    cols = []
    if "news" in by:
        cols.append(f'<section class="col-news" id="news" data-spy>{news_col(by["news"]["title"], news)}</section>')
    if lead:
        body = (video_col(by[lead]["title"], ctx["video"], ctx["embed"], mt) if lead == "video"
                else lead_col(by[lead]["title"], ctx[lead], mt))
        cols.append(f'<section class="col-lead" id="{lead}" data-spy>{body}</section>')
    cols.append(f'<div class="rail">{ait_card(ctx["ait"]) if ctx.get("ait") else ""}</div>')

    # дальше разделы, у каждого своя вёрстка; Нейроний — в конце во всю ширину
    rest = []
    for s in secs:
        k = s["key"]
        if k in ("news", lead) or not ctx.get(k):
            continue
        if k == "author":
            rest.append(author_sec(s["title"], ctx[k], ctx))
        elif k == "research":
            rest.append(lab_sec(s["title"], ctx[k], mt))
        elif k == "edu":
            rest.append(academy_sec(s["title"], ctx[k], mt))
    if ctx.get("nr"):
        rest.append(nr_band(ctx["nr"]))

    socials = "".join(f'<a {ext(u)} aria-label="{esc(n)}" title="{esc(n)}">{SOCIAL.get(n.lower(), esc(n))}</a>'
                      for n, u in ctx["socials"])
    # RU | EN — как на dataist.ai: текущий язык чёрным, второй — ссылкой на этот же выпуск
    langs, parts = ctx.get("langs") or [], []
    for i, l in enumerate(langs):
        if i:
            parts.append('<span class="sep" aria-hidden="true">|</span>')
        if l["current"]:
            parts.append(f'<span class="on" aria-current="true">{esc(l["label"])}</span>')
        elif l["url"]:
            parts.append(f'<a href="{esc(l["url"])}" hreflang="{l["code"]}" lang="{l["code"]}" data-lang="{l["code"]}">{esc(l["label"])}</a>')
        else:
            parts.append(f'<span class="off">{esc(l["label"])}</span>')
    lang_nav = f'<nav class="lang" aria-label="{esc(mt["language"])}">{"".join(parts)}</nav>' if parts else ""
    alternates = "".join(f'<link rel="alternate" hreflang="{l["code"]}" href="{esc(l["url"])}">'
                         for l in langs if (l["url"] or "").startswith("http"))
    og = ""
    if ctx.get("og_image"):
        og = (f'<meta property="og:type" content="article"><meta property="og:title" content="{esc(ctx["title"])}">'
              f'<meta property="og:description" content="{esc(ctx["description"])}"><meta property="og:image" content="{esc(ctx["og_image"])}">'
              f'<meta name="twitter:card" content="summary_large_image">')
        if ctx.get("url"):
            og += f'<meta property="og:url" content="{esc(ctx["url"])}"><link rel="canonical" href="{esc(ctx["url"])}">'

    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(ctx["title"])}</title>
<meta name="description" content="{esc(ctx["description"])}">
{alternates}
<meta name="color-scheme" content="light dark">
{og}
<script>if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))document.documentElement.classList.add('js');try{{if(localStorage.getItem('theme')==='dark')document.documentElement.setAttribute('data-theme','dark')}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&amp;family=Playfair+Display:ital,wght@0,700;0,800;1,500&amp;family=Space+Mono:wght@400;700&amp;display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">{esc(mt["skip"])}</a>
<header class="top"><div class="wrap top-in">
<a class="brand" href="{esc(ctx.get("home") or "https://dataist.ai/")}" aria-label="{esc(ctx["brand"])} — dataist.ai"><span class="mk" aria-hidden="true">i</span></a>
<nav class="nav" aria-label="{esc(mt["contents"])}">{nav}</nav>
<div class="tools">{lang_nav}
<button id="theme" type="button" data-dark="{esc(ctx["to_dark"])}" data-light="{esc(ctx["to_light"])}" aria-label="{esc(ctx["to_dark"])}">
<span class="t-d">{MOON}</span><span class="t-l">{SUN}</span></button></div></div>
</header>

<main id="main">
<div class="wrap front" id="top">
<div class="iss"><span>{esc(issue)}</span><span>{esc(mt["tagline"])}</span>{iss_date}</div>
<h1 class="mast" aria-label="{esc(ctx["brand"])} — {esc(issue)}">{letters}</h1>
<div class="rule" aria-hidden="true"></div>
{ticker}
<div class="spread">{"".join(cols)}</div>
</div>
{"".join(rest)}
</main>

<footer class="ft"><div class="wrap">
<div class="ft-mark rv" aria-hidden="true">{foot_letters}</div>
<div class="ft-row"><div class="soc">{socials}</div>
<span class="made">{esc(mt["made"])} <span class="nr">Nr</span><b>{esc(ctx["made_name"])}</b></span>
<a class="up" href="#top" aria-label="{esc(mt["top"])}" title="{esc(mt["top"])}">{UP}</a></div></div></footer>
{arch_box}
<script>{JS}</script>
</body></html>
'''
