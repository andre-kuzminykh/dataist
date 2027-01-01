/* node shot.js 390x844x2 '#g2' '#f-fly' : снимки мест страницы. Анимации показаны на своём главном кадре */
const { chromium } = require('playwright'); const { OUT, PAGE } = require('./env');
(async () => {
  const [size, ...ids] = process.argv.slice(2), [w, h, d] = size.split('x').map(Number), b = await chromium.launch(), p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: d || 1 }), err = []; p.on('pageerror', e => err.push(e.message));
  await p.goto(PAGE); await p.waitForTimeout(500);
  for (const id of ids) {
    await p.evaluate(id => { document.documentElement.style.scrollBehavior = 'auto'; document.querySelector(id).scrollIntoView({ block: 'start' }); }, id); await p.waitForTimeout(300);
    await p.evaluate(() => Object.values(FILMS).forEach(o => { const r = o.tube.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight && o.film) o.t = o.film.sc.still - .25; })); await p.waitForTimeout(350);
    const f = `${OUT}/shots/${id.replace(/\W/g, '')}_${w}.png`; await p.screenshot({ path: f }); console.log(f);
  }
  console.log(err.length ? err : 'ошибок нет'); await b.close();
})();
