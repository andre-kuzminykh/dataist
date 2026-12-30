/* ссылки на главы и свёрнутые справки открывают нужное место */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env');
(async () => {
  const b = await chromium.launch();
  await Promise.all([[1280, 800, 1], [390, 844, 2]].map(async ([w, h, d]) => {
    const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: d }); const p = await c.newPage(); const err = []; p.on('pageerror', e => err.push(e.message));
    await p.goto(PAGE); await p.waitForTimeout(600);
    for (const id of ['god', 'istochniki', 'prognozy', 'sverka', 'modeli', 'g3']) { await p.evaluate(id => { location.hash = '#' + id; }, id); await p.waitForTimeout(2600); console.log(w, id, JSON.stringify(await p.evaluate(id => { const x = document.getElementById(id); return [x.tagName, x.open, Math.round(x.getBoundingClientRect().top), Math.round(scrollY), document.documentElement.scrollHeight]; }, id))); }
    console.log(w, err.length ? err : 'ошибок нет'); await c.close();
  }));
  await b.close();
})();
