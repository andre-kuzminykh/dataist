/* страница с вкладками: кнопки копирования, лишняя ширина, снимки */
const { chromium } = require('playwright'); const { OUT, TABS } = require('./env');
(async () => {
  const b = await chromium.launch();
  const url = TABS;
  const out = OUT + '/shots/';
  const errs = [];
  const open = async (w, h, scheme) => { const c = await b.newContext({ viewport: { width: w, height: h }, colorScheme: scheme }); const p = await c.newPage(); p.on('pageerror', e => errs.push(e.message)); await p.addInitScript(() => { window.__clip = []; Object.defineProperty(navigator, 'clipboard', { value: { writeText: async s => { window.__clip.push(s); } } }); }); await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(500); return p; };
  const p = await open(1280, 860, 'light');
  await p.screenshot({ path: out + 'n_voice.png' });
  const press = async (hash, i) => { await p.evaluate(h => { location.hash = h }, hash); await p.waitForTimeout(80); await p.locator(hash + ' [data-copy]').nth(i).click(); return p.evaluate(() => window.__clip.at(-1)); };
  const R = {};
  R.all = await press('#voice', 0); R.b3 = await press('#voice', 3);
  await p.locator('#solo').check(); R.nolink = await press('#voice', 0); await p.locator('#solo').uncheck();
  R.art = await press('#article', 0); R.cap = await press('#reels', 0); R.reel = await press('#reels', 1);
  R.tg = await press('#post', 0); R.li = await press('#post', 1); R.x = await press('#post', 2); R.desc = await press('#video', 0);
  require('fs').writeFileSync(OUT + '/clip.json', JSON.stringify(R));
  await p.evaluate(() => { location.hash = '#voice' }); await p.locator('#big').check(); await p.locator('#voice [data-to]').nth(4).click(); await p.waitForTimeout(900);
  await p.screenshot({ path: out + 'n_big.png' });
  for (const h of ['reels', 'post', 'video', 'sources', 'ten']) { await p.evaluate(x => { location.hash = '#' + x }, h); await p.waitForTimeout(150); await p.evaluate(() => scrollTo(0, document.querySelector('.tabs').offsetTop)); await p.waitForTimeout(150); await p.screenshot({ path: out + 'n_' + h + '.png' }); }
  const w = {};
  for (const [name, W] of [['m390', 390], ['m360', 360], ['t768', 768]]) { const q = await open(W, 800, name === 'm360' ? 'dark' : 'light'); for (const h of ['voice', 'article', 'reels', 'post', 'video', 'sources', 'ten']) { await q.evaluate(x => { location.hash = '#' + x }, h); await q.waitForTimeout(120); w[name + ' ' + h] = await q.evaluate(() => document.documentElement.scrollWidth - innerWidth); if (name !== 't768') { await q.evaluate(() => scrollTo(0, document.querySelector('.tabs').offsetTop)); await q.screenshot({ path: out + name + '_' + h + '.png' }); } } }
  console.log('лишняя ширина', JSON.stringify(w)); console.log('ошибки', errs); await b.close();
})();
