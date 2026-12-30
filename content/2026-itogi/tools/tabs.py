"""Собирает страницу со всеми текстами по вкладкам и кнопками копирования: python3 tabs.py куда.html"""
import html,sys
import os,re
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
OUT=sys.argv[1]
read=lambda n:open(B+n,encoding='utf8').read().strip()


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', lambda m: f'<a href="{m[2].replace(chr(34), "%22")}">{m[1]}</a>', s)
    s = re.sub(r'(?<!["=>])(https?://[^\s<]+)', r'<a href="\1">\1</a>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    head, body = cells[0], cells[2:]
    th = ''.join(f'<th>{inline(c)}</th>' for c in head)
    tr = ''.join('<tr>' + ''.join(f'<td{" class=nw" if re.fullmatch("[0-9:–]+", c) else ""} data-l="{html.escape(head[i])}">{inline(c)}</td>' for i, c in enumerate(r)) + '</tr>\n' for r in body)
    return f'<table class="stack"><thead><tr>{th}</tr></thead><tbody>\n{tr}</tbody></table>'


def blocks(text, prefix):
    """Markdown этого пакета в HTML. Возвращает разметку и список разделов для навигации."""
    out, toc, lines, i = [], [], text.split('\n'), 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
            continue
        if l.startswith('## '):
            t = l[3:]
            tc = re.match(r'(\d+:\d\d) — (.*)$', t)
            key = f'{prefix}-{len(toc) + 1}'
            toc.append((key, tc[1] if tc else '', tc[2] if tc else t))
            label = f'<span class="tc">{tc[1]}</span> {inline(tc[2])}' if tc else inline(t)
            out.append(f'<h2 id="{key}">{label}</h2>')
        elif l.startswith('# '):
            out.append(f'<h1>{inline(l[2:])}</h1>')
        elif l.startswith('> '):
            out.append(f'<p class="shot">{inline(l[2:])}</p>')
        elif l.startswith('|'):
            j = i
            while j < len(lines) and lines[j].startswith('|'):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        elif re.match(r'(- |\d+\. )', l):
            tag = 'ul' if l.startswith('- ') else 'ol'
            j, items = i, []
            while j < len(lines) and re.match(r'(- |\d+\. )', lines[j]):
                items.append(f'<li>{inline(re.sub(r"^(- |[0-9]+[.] )", "", lines[j]))}</li>')
                j += 1
            out.append(f'<{tag}>' + '\n'.join(items) + f'</{tag}>')
            i = j
            continue
        elif l[0] in '🟠🟣':
            out.append(f'<p class="dot">{inline(l)}</p>')
        else:
            out.append(f'<p>{inline(l)}</p>')
        i += 1
    return '\n'.join(out), toc


def nav(toc):
    return '<nav class="toc" aria-label="Разделы">' + ''.join(
        f'<button type="button" data-to="{k}">{f"<span class=tc>{tc}</span> " if tc else ""}{inline(t)}</button>' for k, tc, t in toc) + '</nav>'


def num(n):
    return f'{n:,}'.replace(',', '\u00a0')


def plain(t):
    t = re.sub(r'(?m)^#+ ', '', t)
    return re.sub(r'\n{2,}', '\n', t.replace('**', ''))


_blocks=blocks
def blocks(text,prefix):
    # заголовки третьего уровня в раскадровке
    parts=re.split(r'(?m)^### (.*)$',text)
    h,toc=_blocks(parts[0],prefix); out=[h]
    for k in range(1,len(parts),2):
        b,_=_blocks(parts[k+1],prefix+'x'); out.append(f'<h3>{inline(parts[k])}</h3>\n{b}')
    return '\n'.join(out),toc

art=re.sub(r'<!-- scene: \w+ -->\n+','',read('article.md')); art_html,art_toc=blocks(art,'a')
art_n,art_k=len(plain(art)),len(re.sub(r'\s','',plain(art)))

# озвучка
v=read('ozvuchka.md')
total,fast,slow=re.search(r'выходит ([\d:]+)\. Быстро, 170 слов, — ([\d:]+)\. Спокойно, 140 слов, — ([\d:]+)\.',v).groups()
info={}
for r in re.findall(r'(?m)^\| (.*) \|$',v[v.index('<!-- таблица -->'):v.index('<!-- /таблица -->')])[1:]:
    c=[x.strip() for x in r.split('|')]
    if len(c)==4 and re.match(r'(\d+:\d\d|отдельно)$',c[1]): info[c[0]]=c[1:]
sp=v[v.index('## Вступление'):v.index('## Для записи')]
vo,vt=[],[]
for k,p in enumerate(re.split(r'(?m)^## ',sp)[1:],1):
    title,b=p.split('\n',1); title=title.strip(); tc,du,rl=info[title]
    note=''.join(f'<p class="note">{inline(x[1:].strip())}</p>' for x in b.split('\n') if x.startswith('>'))
    ps=[x.strip() for x in b.split('\n') if x.strip() and not x.startswith('>')]
    say='\n'.join(f'<p>{inline(x)}</p>' for x in ps if not x.startswith('↪'))
    link=''.join(f'<p class="link">{inline(x)}</p>' for x in ps if x.startswith('↪'))
    rn='' if rl=='—' else f'<span>{"Рилс "+rl if rl.isdigit() else rl+" для рилсов"}</span>'
    vt.append((f'voice-{k}','' if tc=='отдельно' else tc,title))
    vo.append(f'''<div class="block{" extra" if tc=="отдельно" else ""}" id="voice-{k}">
<h2>{inline(title)}</h2>
<div class="meta"><span class="tc">{tc}</span><span>Длина {du}</span>{rn}<button type="button" class="btn ghost" data-copy="#voice-{k} .say">Скопировать блок</button></div>
{note}<div class="say">
{say}
</div>{link}
</div>''')
rec_html,_=blocks(v[v.index('## Для записи'):].replace('## Для записи','').strip(),'r')
key={t:k for k,_,t in vt}

# рилсы
re_md=read('reels.md'); parts=re.split(r'(?m)^## ',re_md)
intro_html,_=blocks(parts[0].split('\n',1)[1].strip(),'ri')
rowblk={}
for r in re.findall(r'(?m)^\| (.*) \|$',parts[0]):
    c=[x.strip() for x in r.split('|')]
    if len(c)==6 and c[2] in key: rowblk[c[1]]=c[2]
reels_html,re_toc=[],[]
for p in parts[1:]:
    title,body=p.split('\n',1); title=title.strip(); k=f'reel-{len(re_toc)+1}'; re_toc.append((k,'',title))
    m=re.search(r'(?s)^(.*?)\*\*Подпись:\*\* (.*?)\n\n\*\*Источник на экране:\*\* (.*?)\n\n(#.*)',body.strip())
    if m:
        name=title.split('. ',1)[1]; vb=key[rowblk[name]]
        facts,_=blocks(m[1].strip()+'\n\n**Источник на экране:** '+m[3],'x')
        reels_html.append(f'''<section class="reel" id="{k}">
<h2>{inline(title)}</h2>
<div class="facts">{facts}</div>
<div class="cap"><p>{inline(m[2])}</p><p>{html.escape(m[4].strip())}</p></div>
<div class="acts"><button type="button" class="btn" data-copy="#{k} .cap">Скопировать подпись</button><button type="button" class="btn ghost" data-copy="#{vb} .say">Скопировать речь рилса</button></div>
</section>''')
    else:
        rest,_=blocks(body.strip(),'x'); reels_html.append(f'<section class="reel" id="{k}"><h2>{inline(title)}</h2>{rest}</section>')

# пост
po,tg_n=[],0
for k,p in enumerate(re.split(r'(?m)^## ',read('post.md'))[1:],1):
    title,b=p.split('\n',1); b=b.strip(); n=len(b); tg_n=tg_n or n
    lang=' lang="en"' if not re.search('[а-яё]',b) else ''
    po.append(f'''<div class="postbox"><h2>{inline(title.strip())}</h2><div class="meta"><span>{num(n)} знаков</span></div>
<div class="post" id="post-{k}"{lang}>{inline(b)}</div>
<button type="button" class="btn" data-copy="#post-{k}">Скопировать</button></div>''')

# видео
yt=read('youtube.md').split('\n',1)[1].strip()
a=yt.index('**Описание под видео**'); c=yt.index('**Закреплённый комментарий:**'); d=yt.index('**Главы**'); e=yt.index('## Раскадровка')
desc=yt[a:c].replace('**Описание под видео**','').strip(); chap=re.sub(r'<!--.*?-->','',yt[d:e].replace('**Главы**','')).strip()
h1,_=blocks(yt[:a].strip(),'y'); h2,_=blocks(desc,'d'); h3,_=blocks(yt[c:d].strip(),'z'); h4,_=blocks(chap,'c'); h5,yt_toc=blocks(yt[e:].strip(),'vv')
yt_html=(h1.replace('<h2 id="y-1">Упаковка</h2>','<h2 id="y-1">Название и обложка</h2>')+f'<h2 id="y-desc">Описание под видео</h2><div class="box"><div id="desc">{h2}</div><div id="chap">{h4}</div></div>{h3}'+h5)
yt_nav=[('y-1','','Название и обложка'),('y-desc','','Описание под видео')]+yt_toc

src_html,src_toc=blocks(read('sources.md').split('\n',1)[1].strip().replace('(podschet.md)','(https://podschet.local/)'),'s')
pc=read('podschet.md').split('\n',1)[1].strip(); k=pc.index('## Все 156')
pc=pc[:k].replace('## Как считали','## Подсчёт: сколько исследований объясняют «почему»').strip(); pi=pc.index('## '); intro,pc=pc[:pi].strip(),pc[pi:]
full=read('podschet.md'); full=full[full.index('## Все 156'):].split('\n',1)[1].strip()
h,tc_=blocks(pc,'q'); src_html+=h.replace('</h2>','</h2>\n<p>'+inline(intro)+'</p>',1)+f'<details><summary>Все 156 работ с пометками</summary>{blocks(full,"qq")[0]}</details>'
src_toc+=tc_; src_html=src_html.replace('https://podschet.local/','#q-1')
# до 10 из 10: письма копируются кнопкой
ten=read('do-10.md'); buf=[]; n_=0
def quote(m):
    global n_
    n_+=1; ps=[x[1:].strip() for x in m.group(0).strip().split('\n')]; ps=[x for x in ps if x]
    buf.append(f'<div class="letter" id="letter-{n_}">'+''.join(f'<p>{inline(x)}</p>' for x in ps)+f'</div><p><button type="button" class="btn ghost" data-copy="#letter-{n_}">Скопировать текст</button></p>'); return f'\n@@{n_}@@\n'
ten=re.sub(r'(?m)(^>.*\n)+',quote,ten+'\n')
ten_html,ten_toc=blocks(ten,'t')
for i_,b_ in enumerate(buf,1): ten_html=re.sub(rf'<p>@@{i_}@@</p>',lambda m:b_,ten_html)
assert '@@' not in ten_html
page=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tabs.tpl.html'),encoding='utf8').read()
vals=dict(TOTAL=total,FAST=fast,SLOW=slow,VOICE='\n'.join(vo),V_TOC=nav(vt+[('v-rec','','Для записи')]),REC=rec_html,
 ART=art_html,ART_TOC=nav(art_toc),ART_N=num(art_n),
 R_INTRO=intro_html,REELS='\n'.join(reels_html),R_TOC=nav(re_toc),POSTS='\n'.join(po),TG_N=num(tg_n),
 YT=yt_html,YT_TOC=nav(yt_nav),SRC=src_html,SRC_TOC=nav(src_toc),TEN=ten_html,TEN_TOC=nav(ten_toc))
for k,x in vals.items():
    assert '{{'+k+'}}' in page,k
    page=page.replace('{{'+k+'}}',x)
assert '{{' not in page,re.findall(r'\{\{\w+\}\}',page)[:5]
open(OUT,'w',encoding='utf8').write(page)
print('страница',len(page.encode())//1024,'КБ | статья',art_n,art_k,'| пост',tg_n,'| видео',total)
