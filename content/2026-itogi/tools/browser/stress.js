/* быстрая прокрутка всех сцен на шести экранах, ищет ошибки страницы */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env');
(async () => {
  const b = await chromium.launch(); const err = {};
  await Promise.all([[1280, 800, 1], [390, 844, 3], [360, 740, 3], [768, 1024, 2], [1440, 900, 2], [412, 915, 2.625]].map(async ([w, h, d]) => {
    const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: d }); const p = await c.newPage(); p.on('pageerror', e => { const k = (e.stack || e.message).split('\n').slice(0, 5).join(' | '); err[k] = (err[k] || 0) + 1; });
    await p.goto(PAGE); await p.waitForTimeout(700);
    const r = await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; const bad = []; for (const o of Object.values(FILMS)) { o.tube.scrollIntoView({ block: 'center' }); await new Promise(k => setTimeout(k, 90)); if (!o.film) { bad.push('нет ' + o.name); continue; } for (let k = 0; k < 160; k++) { try { o.film.frame(o.film.sc.end * k / 160, .03); } catch (e) { bad.push(o.name + ' ' + (o.film.sc.end * k / 160).toFixed(1) + ' ' + e.message + ' ' + (e.stack || '').split('\n')[1]); break; } } } return [bad, document.documentElement.scrollWidth === document.documentElement.clientWidth, FILMS.year.W, FILMS.year.H, FILMS.year.n]; });
    console.log(w, h, d, JSON.stringify(r)); await c.close();
  }));
  console.log(Object.keys(err).length ? err : 'ошибок страницы нет'); await b.close();
})();
