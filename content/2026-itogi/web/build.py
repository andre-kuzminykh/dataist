# -*- coding: utf-8 -*-
"""Собирает страницу эссе в один файл: текст из ../article.md, источники из ../sources.md, анимации и шрифты из этой папки.

python3 content/2026-itogi/web/build.py              обновляет thoughts/2027-chego-zhdat-ot-ii/index.html
python3 content/2026-itogi/web/build.py proba.html   и вдобавок пишет копию для просмотра, без тегов сайта

Где что: figs.py — подписи, кнопки и таблицы под анимациями, а ещё прогнозы для формы и сверки (BETS).
film.js — точки, свечение, буквы. scenes1–3.js — сами сцены. page.js — ползунки, кнопки, прокрутка.

Для видео. Кадр сцены зависит только от времени: F=Film(блок,SC.kettle), F.size(ширина,высота,вертикально),
F.frame(секунда,шаг). Поэтому любую сцену можно остановить, растянуть под голос и записать в любом размере."""
import re,sys,json,base64,html,os
H=os.path.dirname(os.path.abspath(__file__))+'/'; C=H+'../'; ROOT=H+'../../../'; sys.dont_write_bytecode=True; sys.path.insert(0,H)
from figs import FIG,BETS,link
SLUG='2027-chego-zhdat-ot-ii'; URL=f'https://dataist.ai/thoughts/{SLUG}/'; TITLE='2027: чего ждать от ИИ'; DATE='2026-12-30'
SUB='Одиннадцать прогнозов и год, из которого они выросли'
DESC='В 2026-м ответы приходили быстрее, чем их успевали понять. Что из этого выйдет в 2027 году: одиннадцать прогнозов с вероятностями о математике, агентах, деньгах, правилах, мозге и о нас самих.'
rd=lambda p:open(p,encoding='utf8').read()
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
def nb(s):
    """неразрывные пробелы по правилам русского набора, теги не трогаем"""
    def f(x):
        x=re.sub(r'(?<=\d) (?=\d{3}(?!\d))','\u00a0',x); x=re.sub(r'(?<=\d) (?=[а-яёА-ЯЁ$%])','\u00a0',x); x=re.sub(r'(?<=[A-Za-z]) (?=\d)','\u00a0',x)
        for _ in range(2): x=re.sub(r'(?<![а-яёА-ЯЁa-zA-Z0-9])([а-яёА-ЯЁ]{1,2}) (?=\S)','\\1\u00a0',x)
        x=re.sub(r' (?=[—–])','\u00a0',x); x=re.sub(r' (?=(?:бы|же|ли|ли,|бы,|же,)(?![а-яё]))','\u00a0',x); return x
    g=lambda x:re.sub(r'(?<![\w\-])((?:[Кк]ое|[Пп]о)-[а-яё]+|[а-яёА-ЯЁ]+-(?:то|нибудь|либо|за)|И[ИТ]-[а-яё]{1,14}|\d+(?:-[а-яё]+|(?:,\d+)?–\d+(?:,\d+)?)|[A-Za-z]+(?:-[A-Za-z0-9.]*[A-Za-z0-9])+)(?![\w\-])',lambda m:m.group(1) if len(m.group(1))>22 else f'<span class="nb">{m.group(1)}</span>',x)
    return ''.join(p if p.startswith('<') else g(f(p)) for p in re.split(r'(<[^>]+>)',s))
def inl(s):
    s=html.escape(s,quote=False); s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    return nb(re.sub(r'\[([^\]]+)\]\(([^)\s]+(?:\([^)]*\)[^)\s]*)?)\)',lambda m:link(m.group(2),m.group(1)),s))
def waffle(p):
    """квадрат 10 на 10: закрашено p клеток из ста, снизу вверх"""
    f,r=divmod(p,10); d=''.join([f'M0 {10-f}h10v{f}H0z' if f else '', f'M0 {9-f}h{r}v1H0z' if r else '']); c='#ff8c21' if p>50 else '#ac8eff'
    g=''.join(f'M{i} 0v10M0 {i}h10' for i in range(1,10))
    return f'<svg viewBox="0 0 10 10" aria-hidden="true"><path fill="#2e1668" d="M0 0h10v10H0z"/><path fill="{c}" d="{d}"/><path stroke="#0d061d" stroke-width=".2" fill="none" d="{g}"/></svg>'
def figure(n):
    f=FIG[n]; o=[f'<figure class="film" id="f-{n}">',f'<div class="tube{" tap" if f["tap"] else ""}" data-scene="{n}" role="img" aria-label="{html.escape(f["alt"])}"></div>']
    o.append(f'<div class="under"><figcaption>{nb(f["cap"])}</figcaption><button type="button" class="pp" aria-label="Остановить анимацию"></button></div>')
    if f['ctl']: o.append(f'<div class="ctl">{f["ctl"]}</div>')
    if f['data']: o.append(f'<details class="data"><summary>{f["summary"]}</summary>{nb(f["data"])}</details>')
    return '\n'.join(o+['</figure>'])
SHORT={1:'Математики',2:'Агенты',3:'Деньги',4:'Правила',5:'Мозг',6:'Прогнозы',7:'Мы'}
def body(md):
    bl=[b for b in re.split(r'\n\s*\n',md.strip()) if b.strip()]; o=[]; i=0; open_t=False
    def T(x):
        nonlocal open_t
        if x and not open_t: o.append('<div class="t">'); open_t=True
        if not x and open_t: o.append('</div>'); open_t=False
    def items(k):
        r=[]
        while k<len(bl) and bl[k][0] in '🟠🟣': r.append((bl[k][0],bl[k][1:].strip())); k+=1
        return r,k
    def ul(r):
        if re.match(r'\*\*\d+%:\*\* ',r[0][1]):
            h=[]
            for _,x in r:
                m=re.match(r'\*\*(\d+)%:\*\* (.*)$',x,re.S); p=int(m.group(1)); s=m.group(2); h.append(f'<li{"" if p>50 else " class=lo"}>{waffle(p)}<b>{p}%</b><span>{inl(s[0].upper()+s[1:])}</span></li>')
            return '<ul class="bets">'+''.join(h)+'</ul>'
        return '<ul class="dots">'+''.join(f'<li{" class=v" if e=="🟣" else ""}>{inl(x)}</li>' for e,x in r)+'</ul>'
    while i<len(bl):
        b=bl[i].strip()
        if b.startswith('# '): i+=1; continue
        m=re.match(r'## (\d)\. (.*)',b)
        if m: T(0); k=int(m.group(1)); o.append(f'<h2 id="{"prognozy" if k==6 else "g"+str(k)}"><span aria-hidden="true">{k} из 7</span>{nb(html.escape(m.group(2)))}</h2>'); i+=1; continue
        m=re.match(r'<!-- scene: (\w+) -->',b)
        if m: T(0); o.append(figure(m.group(1))); i+=1; o.append(MINE if m.group(1)=='scores' else ''); continue
        T(1)
        if b.startswith('**Чего я жду.**'):
            o.append('<section class="wait"><h3>Чего я жду</h3>'); s=b[len('**Чего я жду.**'):].strip(); o.append(f'<p>{inl(s)}</p>'); i+=1
            while bl[i][0] not in '🟠🟣': o.append(f'<p>{inl(bl[i].strip())}</p>'); i+=1
            r,i=items(i); o.append(ul(r)+'</section>'); continue
        if b[0] in '🟠🟣': r,i=items(i); o.append(ul(r)); continue
        o.append(f'<p>{inl(b)}</p>'); i+=1
    T(0); return '\n'.join(x for x in o if x)
MINE='<div class="t"><section class="mine"><h3>Поставьте свои числа</h3><p>'+nb('Подвиньте ползунки: оранжевым стоит моя вероятность, белым будет ваша. Числа останутся только в вашем браузере.')+'</p><ol>'+''.join(f'<li><label for="b{i}">{nb(t)}</label><div class="two"><span class="me">я {p}%</span><input type="range" id="b{i}" min="0" max="100" step="5" value="50" data-me="{p}"><output for="b{i}">вы ?</output></div></li>' for i,(p,t,_) in enumerate(BETS))+'</ol><div class="row"><button type="button" class="btn big">Скопировать мои прогнозы</button></div><p class="say" aria-live="polite"></p><textarea hidden readonly aria-label="Ваши прогнозы"></textarea></section></div>'
def sources():
    """только то, что есть в эссе: утверждение и ссылки, служебные пометки остаются в репозитории"""
    t=rd(C+'sources.md'); o=[]; stop=('Только в озвучке','Разборы','Что сверить','Чего в текстах')
    for part in re.split(r'\n## ',t)[1:]:
        name,rest=part.split('\n',1)
        if name.startswith(stop): continue
        li=[]
        for l in rest.split('\n'):
            if not l.startswith('| ') or l.startswith('| Что сказано'): continue
            c=[x.strip() for x in l.strip().strip('|').split(' | ')]; claim,src=c[0],c[1]; note=c[2] if len(c)>2 else ''
            if name=='Прогнозы': assert 'http' in src and not re.search(r'\b[Вв]аш',claim+src),l; li.append(f'<li><strong>{inl(claim)}.</strong> {inl(src.rstrip("."))}.</li>'); continue
            if 'http' not in src: continue
            tag=' <small>данные самой компании</small>' if re.search('анные компании|лова самой команды|лова компании',note) else ' <small>препринт</small>' if 'репринт' in note else ''
            src=src.replace('[ваш кейс на dataist.ai, 11 мая]','[кейс на dataist.ai]').replace('[ваша колонка «10 причин провала ИИ-трансформации»]','[колонка «10 причин провала ИИ-трансформации»]').replace('[ваше эссе от 11 марта]','[эссе на dataist.ai]')
            assert not re.search(r'\b[Вв]аш',claim+src),(claim,src)
            li.append(f'<li>{inl(claim)}: {inl(src)}{tag}</li>')
        if li: o.append(f'<h3>{nb(html.escape(name))}</h3><ul>'+''.join(li)+'</ul>')
    k=t.index('## Разборы на dataist.ai'); own=re.findall(r'^- (\[.+\))$',t[k:t.index('\n## ',k+5)],re.M); assert len(own)>5,own
    o.append('<h3>Разборы «Датаиста» по этим темам</h3><ul>'+''.join(f'<li>{inl(x)}</li>' for x in own)+'</ul>')
    return ''.join(o)
def paras(md):
    o=[]
    for b in re.split(r'\n\s*\n',md.strip()):
        b=b.strip(); o.append(('li',b[0],b[1:].strip()) if b[0] in '🟠🟣' else ('p','',b))
    h='';k=0
    while k<len(o):
        if o[k][0]=='li':
            h+='<ul class="dots">'
            while k<len(o) and o[k][0]=='li': h+=f'<li{" class=v" if o[k][1]=="🟣" else ""}>{inl(o[k][2])}</li>'; k+=1
            h+='</ul>'
        else: h+=f'<p>{inl(o[k][2])}</p>'; k+=1
    return h
def build(site):
    md=rd(C+'article.md'); i=md.index('## Справка: год по месяцам'); j=md.index('## Справка: кто из моделей впереди'); main,god,who=md[:i],md[i:j].split('\n',1)[1],md[j:].split('\n',1)[1]
    text=body(main); chars=len(re.sub(r'<!--.*?-->|\*\*|^#+ ','',main,flags=re.M)); mins=round(chars/1350)
    rules=''.join(f'<li><strong>{p}%.</strong> {nb(html.escape(t))}. {nb(html.escape(h))}.</li>' for p,t,h in BETS)
    check=f'<p>{nb("Сверка 29 декабря 2027 года. Каждый прогноз либо сбылся, либо нет, и вот по какому признаку:")}</p><ul class="dots">{rules}</ul><p>{nb("Потом посчитаем очки Брайера: из вероятности вычитаем исход, 1 или 0, и возводим в квадрат. Чем меньше среднее, тем лучше. Кто везде поставит 50%, получит 0,25. Если я верно оцениваю сам себя, у меня выйдет около 0,17.")}</p>'
    exp=sum(p*(100-p) for p,_,_ in BETS)/11/1e4; assert abs(exp-.17)<.005,exp
    px=''.join(f"@font-face{{font-family:Literata;font-weight:{w};src:url(data:font/woff2;base64,{b64(H+'fonts/literata-'+a+'-'+str(w)+'-normal.woff2')}) format('woff2');unicode-range:{u};font-display:swap}}\n" for w in (400,700) for a,u in (('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212')))
    css=rd(H+'font.css')+px+rd(H+'style.css')
    pp=json.loads(rd(H+'papers.json')); js='window.PAPERS='+json.dumps(pp,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n(function(){\n'+'\n'.join(rd(H+f) for f in ('film.js','scenes1.js','scenes2.js','scenes3.js'))+rd(H+'page.js')+'\n})();'
    toc=''.join(f'<a href="#{"prognozy" if k==6 else "g"+str(k)}"><b>{k}</b>{v}</a>' for k,v in SHORT.items())
    logo='<svg viewBox="0 0 5 5" aria-hidden="true" shape-rendering="crispEdges"><path fill="#8659ff" d="M0 0h1v5H0zM1 0h2v1H1zM1 4h2v1H1zM3 1h1v3H3z"/><path fill="#ff8c21" d="M4 0h1v1H4z"/></svg>'
    head=f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>{TITLE}</title>
'''+('' if site else f'<meta name="claude:search" content="Эссе «2027: чего ждать от ИИ» с точечными анимациями. Одиннадцать прогнозов на 2027 год с вероятностями: математика, агенты, деньги, правила, мозг. Внутри год по месяцам, расклад сил между моделями, источники и форма, куда читатель ставит свои проценты.">\n')+f'''<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0a0418">
<meta name="description" content="{DESC}">
'''
    if site: head+=f'''<meta name="robots" content="max-image-preview:large">
<link rel="icon" type="image/png" href="https://dataist.ai/favicon.png">
<link rel="apple-touch-icon" href="https://dataist.ai/favicon.png">
<meta property="og:site_name" content="Датаист / Мысли">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:type" content="article">
<meta property="og:url" content="{URL}">
<link rel="canonical" href="{URL}">
<meta property="og:image" content="{URL}cover.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="article:published_time" content="{DATE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{URL}cover.jpg">
<script src="https://telegram.org/js/telegram-web-app.js" defer></script>
<script type="application/ld+json">
{json.dumps({"@context":"https://schema.org","@type":"Article","headline":TITLE,"url":URL,"mainEntityOfPage":{"@type":"WebPage","@id":URL},"inLanguage":"ru","author":{"@type":"Person","name":"@andre_dataist"},"publisher":{"@type":"Organization","name":"Dataist AI","logo":{"@type":"ImageObject","url":"https://dataist.ai/AIT_logo.png"}},"description":DESC,"image":URL+"cover.jpg","datePublished":DATE},ensure_ascii=False,indent=1)}
</script>
'''
    ty='чего ждать от ИИ'
    page=head+f'''<style>
/* Шрифты Departure Mono (Helena Zhang) и Literata (The Literata Project Authors), лицензия SIL OFL 1.1 */
{css}</style>
<noscript><style>.tube,.pp,.ctl,.mine{{display:none}}.ty:before{{content:"2027: "}}h1{{padding-top:30px;font-size:min(48px,6.4vw)!important}}</style></noscript>
</head>
<body>
<header class="top"><div><a class="logo" href="https://dataist.ai/">{logo}Датаист</a><a class="x" href="#god">Год по месяцам</a><a class="x" href="#istochniki">Источники</a><a href="#prognozy">Прогнозы</a></div><p class="bar" aria-hidden="true"><i></i></p></header>
<main>
<div class="hero">
<div class="tube" data-scene="hero" role="img" aria-label="Светящиеся точки складываются в число 2026, а потом в 2027. Из нуля выглядывают глаза"></div>
<h1 aria-label="{TITLE}"><span class="ty" aria-hidden="true">{ty}</span><i class="cur" aria-hidden="true"></i></h1>
<p class="sub">{SUB}</p>
<p class="by">30 декабря 2026, читать {mins} минут</p>
<nav class="toc" aria-label="Главы">{toc}</nav>
</div>
<nav class="rail" aria-label="Главы">{re.sub('<b>[0-9]</b>','',toc)}</nav>
<article>
{text}
</article>
<section class="end" aria-label="Справки">
<details class="fold" id="sverka"><summary>Как будем сверять прогнозы</summary><div>{check}</div></details>
<details class="fold" id="god"><summary>Год по месяцам</summary><div>{paras(god)}</div></details>
<details class="fold" id="modeli"><summary>Кто из моделей впереди</summary><div>{paras(who)}</div></details>
<details class="fold" id="istochniki"><summary>Источники</summary><div class="src">{sources()}</div></details>
</section>
</main>
<footer><p>{nb("Каждый день «Датаист» разбирает новые исследования об ИИ простым языком.")} <a href="https://dataist.ai/">dataist.ai</a></p><p>{nb("Все картинки на этой странице живые: их рисует код из тысячи с небольшим точек, по данным из источников выше. Условные схемы так и подписаны.")}</p></footer>
<script>
{js}
</script>
</body>
</html>
'''
    if site: page=page.replace('</script>\n</body>','</script>\n<script>window.addEventListener("load",function(){{var g=window.Telegram&&Telegram.WebApp;if(g&&g.initData){{g.ready();g.expand()}}}})</script>\n</body>'.replace('{{','{').replace('}}','}'))
    assert page.count('claude:search')==(0 if site else 1); return page,chars,mins
if __name__=='__main__':
    d=ROOT+'thoughts/'+SLUG+'/'; os.makedirs(d,exist_ok=True); q,c,m=build(True); open(d+'index.html','w',encoding='utf8').write(q)
    if len(sys.argv)>1: open(sys.argv[1],'w',encoding='utf8').write(build(False)[0])
    print('знаков в эссе',c,'| минут',m,'| страница, КБ',len(q.encode())//1024)
