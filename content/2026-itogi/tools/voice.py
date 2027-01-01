"""Пересчитывает время блоков в ozvuchka.md: таблицу и длину без «Тормозов». Сам текст не трогает."""
import os,re
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
p=B+'ozvuchka.md'
t=open(p,encoding='utf8').read()
MID,GAP=1000,2
f=lambda s:f'{int(round(s))//60}:{int(round(s))%60:02d}'
body=t[:t.index('## Для записи')]
H=list(re.finditer(r'(?m)^## (.*)$',body)); T=0; rows=[]; total=0
REEL={'Свадьба':'1','Пятнадцать минут':'2','Экзамен':'3','Два доказательства':'4','Шаг и день':'5','Мозг червя, тело мухи':'6','Тормоза':'7','Год за две минуты':'8','Семь прогнозов':'9','Финал':'—','Вступление':'—'}
SOLO='Год за две минуты'
for i,m in enumerate(H):
    b=body[m.end(): H[i+1].start() if i+1<len(H) else len(body)]
    ps=[l.strip() for l in b.split('\n') if l.strip() and not l.startswith('>')]
    n=len(' '.join(x for x in ps if not x.startswith('↪'))); k=len(' '.join(x[1:].strip() for x in ps if x.startswith('↪')))
    assert n/950*60<180,(m.group(1),n)
    if m.group(1)==SOLO: rows.append(f'| {SOLO} | отдельно | {f(n/MID*60)} | {REEL[SOLO]} |'); continue
    rows.append(f'| {m.group(1)} | {f(T)} | {f(n/MID*60)} | {REEL[m.group(1)]} |'); T+=(n+k)/MID*60+GAP; total+=n+k
    if m.group(1)=='Тормоза': CUT=(n+k)/MID*60+GAP
    if m.group(1)=='Пятнадцать минут': N15=n
tab=('<!-- таблица -->\n'
 f'В бодром темпе, 155 слов в минуту, выходит {f(T)}. Быстро, 170 слов, — {f(total/1100*60+GAP*(len(H)-1))}. Спокойно, 140 слов, — {f(total/900*60+GAP*(len(H)-1))}. Время в таблице, в `reels.md` и в главах для YouTube посчитано для 155 слов, после записи сверьте его.\n\n'
 f'**Как узнать свой темп.** Прочитайте вслух с секундомером блок «Пятнадцать минут». Вышла минута — всё видео займёт около {f(T)}. Минута десять — около {f(total/(N15/70*60)*60+GAP*(len(H)-1))}.\n\n'
 '| Блок | Начало | Длина | Рилс № |\n|---|---|---|---|\n'+'\n'.join(rows)+'\n<!-- /таблица -->')
t=re.sub(r'<!-- таблица -->(.*?<!-- /таблица -->)?',lambda m:tab,t,count=1,flags=re.S)
t,k=re.subn(r'(уберите «Тормоза»: останется )\d+:\d\d',lambda m:m.group(1)+f(T-CUT),t); assert k==1,'в разделе «Для записи» пропала фраза про «Тормоза»'
open(p,'w',encoding='utf8').write(t)
print('\n'.join(rows)); print('итого',f(T),'| знаков',total,'| слов',len(re.findall(r'\w+',body)))
