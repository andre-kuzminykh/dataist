"""Один файл с обеими версиями газеты: RU | EN в шапке переключает версию прямо в файле (без сайта).
python3 bundle.py ru.html en.html out.html"""
import sys

ru, en, out = sys.argv[1:4]


def load(p):
    return open(p, encoding="utf-8").read().replace("</script", "<\\/script")


SHELL = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Датаист № 1 · 27 ноября 2026</title>
<style>html,body{margin:0;height:100%;background:#fff;overflow:hidden}iframe{display:block;border:0;width:100%;height:100%}</style></head>
<body><iframe id="page" name="dataist-bundle" title="Датаист" allow="autoplay; fullscreen; encrypted-media; picture-in-picture" allowfullscreen></iframe>
<script type="text/plain" id="p-ru">@@RU@@</script>
<script type="text/plain" id="p-en">@@EN@@</script>
<script>
(function(){
  var f=document.getElementById('page'),url=null;
  function show(l){
    var s=document.getElementById('p-'+l);if(!s)return;
    var html=s.textContent.replace(/<\\\\\\/script/g,'<\\/script');
    var u=URL.createObjectURL(new Blob([html],{type:'text/html'}));
    f.src=u;if(url)setTimeout(function(old){return function(){URL.revokeObjectURL(old)}}(url),5000);url=u;
    document.documentElement.lang=l;
    try{history.replaceState(null,'','#'+l)}catch(e){}
  }
  addEventListener('message',function(e){if(e.source===f.contentWindow&&e.data&&e.data.dataistLang)show(e.data.dataistLang)});
  show(location.hash==='#en'?'en':'ru');
})();
</script></body></html>
"""
html = SHELL.replace("@@RU@@", load(ru)).replace("@@EN@@", load(en))
open(out, "w", encoding="utf-8").write(html)
print(out, round(len(html.encode()) / 1e6, 1), "MB")
