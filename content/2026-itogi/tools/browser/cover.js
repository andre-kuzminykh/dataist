/* node cover.js : обложка 1200 на 630 из заставки, путь первым аргументом */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env');
const PP = require('fs').readFileSync(ROOT + '/content/2026-itogi/web/papers.json', 'utf8');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 600, height: 315 }, deviceScaleFactor: 2 }); p.on('pageerror', e => console.log('ERR', e.message));
  await p.addInitScript('window.PAPERS=' + PP); await p.goto('file://' + __dirname + '/sheet.html');
  await p.evaluate(async () => {
    await document.fonts.load('11px DM', 'я0'); document.body.innerHTML = ''; document.body.style.cssText = 'margin:0;background:#0a0418'; const box = document.createElement('div'); box.className = 'tube'; box.style.cssText = 'position:relative;width:600px;height:315px;overflow:hidden;border:0;margin:0'; document.body.appendChild(box);
    const F = Film(box, F => { const s = SC.hero(F), ov = s.over, lay = s.lay; s.over = (t, b, u) => { ov(t, b, u); F.text('чего ждать от ИИ', F.cx, 236, CREAM, { k: 3, a: 'c' }); }; return s; });
    F.size(600, 315, false); for (let t = 5; t < 9.05; t += .05) F.frame(t, .05);
    for (const c of box.querySelectorAll('canvas')) c.style.cssText = 'position:absolute;left:0;top:0;' + (c.className === 'gl' ? 'width:' + c.width * G + 'px;height:' + c.height * G + 'px;image-rendering:auto' : 'width:600px;height:315px;image-rendering:pixelated');
  });
  await p.screenshot({ path: process.argv[2] || OUT + '/cover.jpg', type: 'jpeg', quality: 90 }); await b.close();
})();
