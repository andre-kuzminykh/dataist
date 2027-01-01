/* node full.js 390 844 1 phone 6 2 .5 : вся страница листами; ширина, высота, касание, метка, в ряд, рядов, уменьшение */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env'); const path = require('path'), { execFileSync } = require('child_process');
(async () => {
  const [, , w, h, touch, tag, cols, rows, k] = process.argv, b = await chromium.launch(), c = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1, hasTouch: touch === '1', isMobile: touch === '1' }), p = await c.newPage(), err = []; p.on('pageerror', e => err.push(e.message));
  await p.goto(PAGE); await p.waitForTimeout(500); await p.evaluate(() => document.documentElement.style.scrollBehavior = 'auto');
  const H = await p.evaluate(() => document.documentElement.scrollHeight), step = +h - 70, out = [];
  for (let y = 0; y < H - 80; y += step) {
    await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(140); await p.evaluate(() => Object.values(FILMS).forEach(o => { const r = o.tube.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight && o.film) o.t = o.film.sc.still - .25; })); await p.waitForTimeout(300);
    const f = `${OUT}/shots/full_${tag}_${String(out.length).padStart(2, '0')}.png`; await p.screenshot({ path: f }); out.push(f);
  }
  await b.close(); console.log(tag, H, out.length, err.length ? err : 'ошибок нет');
  execFileSync('python3', ['-c', `
from PIL import Image
import sys
f=sys.argv[1].split(','); C=${cols}; R=${rows}; k=${k}; n=C*R
for s in range(0,len(f),n):
    im=[Image.open(x).convert('RGB') for x in f[s:s+n]]; im=[i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS) for i in im]; w,h=im[0].size
    S=Image.new('RGB',(C*(w+8),((len(im)+C-1)//C)*(h+8)),(90,90,90))
    for i,x in enumerate(im): S.paste(x,((i%C)*(w+8),(i//C)*(h+8)))
    p='${OUT}/shots/sheet_${tag}_%d.png'%(s//n); S.save(p); print(p,S.size)
`, out.join(',')], { stdio: 'inherit' });
})();
