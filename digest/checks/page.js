// Проверка страницы для владельца, собранной digest/page/make.py. Из корня репозитория:
//   node digest/checks/page.js /tmp/page [--shots папка]
// Страница открывается с ограничениями, похожими на хостинг артефактов: только свои файлы и шрифты Google.
const { chromium, args, report, fs, path } = require('./lib.js'), http = require('http');
const { dirs: [dir], shots } = args(), TYPE = { html: 'text/html; charset=utf-8', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', gif: 'image/gif', mp4: 'video/mp4' };
const CSP = "default-src 'self' 'unsafe-inline' data: blob:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; frame-src 'self'; connect-src 'self'";
const srv = http.createServer((q, r) => {
  let p = path.join(dir, decodeURIComponent(q.url.split('?')[0])); if (p.endsWith('/')) p += 'index.html';
  if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  const b = fs.readFileSync(p), h = { 'content-type': TYPE[p.split('.').pop()] || 'application/octet-stream', 'accept-ranges': 'bytes', 'content-security-policy': CSP }, m = /bytes=(\d+)-(\d*)/.exec(q.headers.range || '');
  if (!m) { r.writeHead(200, h); return r.end(b); }
  const s = +m[1], e = m[2] ? +m[2] : b.length - 1; r.writeHead(206, { ...h, 'content-range': `bytes ${s}-${e}/${b.length}` }); r.end(b.subarray(s, e + 1));
});
srv.listen(0, async () => {
  const url = `http://127.0.0.1:${srv.address().port}/`, b = await chromium.launch(), bad = [];
  const open = async (w, h, scheme = 'light') => {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, colorScheme: scheme }), p = await ctx.newPage();
    p.on('pageerror', e => bad.push(`${w}: ошибка скрипта ${e.message}`)); p.on('console', m => m.type() === 'error' && bad.push(`${w}: ${m.text().slice(0, 140)}`));
    await p.goto(url, { waitUntil: 'load' }); return { ctx, p };
  };
  const frame = (p, name) => p.frames().find(f => f.url().includes(`/${name}/`));
  await Promise.all([
    ...[[360, 740, 'dark'], [390, 844, 'light'], [720, 900, 'dark'], [1440, 900, 'light']].map(async ([w, h, c]) => {
      const { ctx, p } = await open(w, h, c);
      await p.evaluate(async () => { for (const i of document.images) i.loading = 'eager'; await Promise.all([...document.images].filter(i => i.getAttribute('src') && !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; }))); });
      const left = await p.evaluate(() => (document.documentElement.outerHTML.match(/@@\w+@@/g) || []).join(' ')); if (left) bad.push(`не подставлено: ${left}`);
      const m = await p.evaluate(() => ({ over: document.documentElement.scrollWidth - innerWidth, broken: [...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src')),
        small: [...document.querySelectorAll('body *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 13).length }));
      if (m.over > 0) bad.push(`ширина ${w}: прокрутка вбок на ${m.over} px`); if (m.broken.length) bad.push(`ширина ${w}: битые картинки ${m.broken}`); if (m.small) bad.push(`ширина ${w}: текста мельче 13 px — ${m.small}`);
      if (shots) await p.screenshot({ path: path.join(shots, `page-${w}-${c}.png`), fullPage: true });
      await ctx.close();
    }),
    // тап по обложке внутри письма открывает газету и подсвечивает её вкладку; английское письмо без битых картинок
    ...[[390, 844], [1280, 860]].map(async ([w, h]) => {
      const { ctx, p } = await open(w, h); await p.locator('.ph').nth(1).click(); await p.waitForTimeout(700);
      await p.frameLocator('#frame').locator('a:has(img)').first().click(); await p.waitForTimeout(2000);
      const tab = await p.locator('[data-t][aria-pressed=true]').textContent(); if (tab !== 'Газета') bad.push(`${w}: тап по обложке открыл «${tab}», а не газету`);
      await p.locator('[data-t="en"]').click(); await p.waitForTimeout(900);
      const n = await frame(p, 'en').evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth).length); if (n) bad.push(`${w}: в английском письме битых картинок ${n}`);
      await ctx.close();
    }),
    // обложка на стене открывается крупно
    (async () => {
      const { ctx, p } = await open(1280, 860); await p.locator('.wall button').nth(30).click(); await p.waitForTimeout(800);
      if (!await p.locator('#bigi').evaluate(i => i.complete && i.naturalWidth > 0)) bad.push('обложка со стены не открылась'); await ctx.close();
    })(),
    // кнопки «В письме» и «В газете» открывают нужный раздел
    ...[0, 1, 2, 3].map(async i => {
      const { ctx, p } = await open(390, 844), btn = p.locator('.fx .act button').nth(i); if (!await btn.count()) return ctx.close();
      const [v, at] = await btn.evaluate(e => [e.dataset.v, e.dataset.at]); await btn.scrollIntoViewIfNeeded(); await btn.click(); await p.waitForTimeout(3500);
      const top = await frame(p, v).evaluate(a => Math.round(document.getElementById(a).getBoundingClientRect().top), at); if (top < -5 || top > 200) bad.push(`кнопка ${v}#${at}: раздел на ${top} px от верха`);
      await ctx.close();
    })]);
  report('страница ' + dir, [...new Set(bad)]); await b.close(); srv.close();
});
