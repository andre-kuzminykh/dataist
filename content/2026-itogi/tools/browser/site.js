/* страница так, как её отдаст сайт: обложка, шрифты, метки для поиска; скрипт Telegram нарочно не грузится */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env'); const http = require('http'), fs = require('fs'), path = require('path'), R = require('./env').ROOT;
(async () => {
  const s = http.createServer((q, r) => { let p = path.join(R, decodeURIComponent(q.url.split('?')[0])); if (p.endsWith('/')) p += 'index.html'; fs.readFile(p, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': /html$/.test(p) ? 'text/html; charset=utf-8' : /jpg$/.test(p) ? 'image/jpeg' : 'application/octet-stream' }); r.end(d || ''); }); }).listen(0);
  const port = s.address().port, b = await chromium.launch();
  for (const [w, h, d] of [[1440, 900, 1], [390, 844, 2]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: d }), err = [], bad = []; p.on('pageerror', e => err.push(e.message)); p.on('console', m => m.type() === 'error' && err.push(m.text().slice(0, 140))); p.on('requestfailed', q => bad.push(q.url()));
    await p.route('https://telegram.org/**', r => r.abort()); await p.goto(`http://127.0.0.1:${port}/thoughts/2027-chego-zhdat-ot-ii/`); await p.waitForTimeout(9000); await p.screenshot({ path: `${OUT}/shots/site_${w}.png` });
    console.log(w, JSON.stringify(await p.evaluate(() => ({ t: document.title, og: document.querySelector('meta[property="og:image"]').content, canon: document.querySelector('link[rel=canonical]').href, ld: JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent).datePublished, sw: document.documentElement.scrollWidth, scenes: document.querySelectorAll('[data-scene]').length }))), 'ошибки:', err, 'не загрузилось:', bad); await p.close();
  }
  await b.close(); s.close();
})();
