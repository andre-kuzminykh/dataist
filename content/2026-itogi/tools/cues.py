"""Каждая цитата раскадровки должна стоять в своём блоке озвучки."""
import os,re
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
o=open(B+'ozvuchka.md',encoding='utf8').read(); y=open(B+'youtube.md',encoding='utf8').read()
bl={m.group(1):m.group(2) for m in re.finditer(r'(?ms)^## (.*?)$(.*?)(?=^## |\Z)',o)}
norm=lambda s:re.sub(r'[«»„“.!?…]','',s).lower().strip()
sb=y[y.index('## Раскадровка'):y.index('## Монтаж')]; bad=0;n=0
order=[m for m in re.findall(r'(?m)^### (.*)$',sb)]; print('порядок совпадает:',order==[k for k in bl if k in order])
for m in re.finditer(r'(?ms)^### (.*?)$(.*?)(?=^### |\Z)',sb):
    for row in re.findall(r'(?m)^\| (.*?) \|',m.group(2)):
        for q in re.findall(r'«([^«»]+)»',row):
            n+=1
            if norm(q) not in norm(bl[m.group(1)]): bad+=1; print('НЕТ',m.group(1),'|',q)
print('цитат',n,'не найдено',bad)
