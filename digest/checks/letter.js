// Проверка письма. Из корня репозитория:
//   node digest/checks/letter.js digest/preview/ru digest/preview/en [--shots папка]
// Смотрит: ширины 320–1440, битые картинки, правила владельца (нет «…» и счётчиков), вид без стилей и без картинок, вес.
const { chromium, wire, issue, args, report, fs, path } = require('./lib.js');
const { dirs, shots } = args();
const COUNT = /(^|[^\d-])\d+ (новост|видео\b|видео ·|пост(ов|а)?\b|исследован|урок|stories|papers|posts|videos|articles)/i;

(async () => {
  const b = await chromium.launch();
  await Promise.all(dirs.map(async dir => {
    const it = issue(dir), bad = [], notes = [], url = `https://dataist.ai/${it.base}/email.html`;
    const open = async (w, o = {}) => {
      const ctx = await b.newContext({ viewport: { width: w, height: 844 }, deviceScaleFactor: o.dpr || 1 }), lost = await wire(ctx, it);
      if (o.noimg) await ctx.route(/\.(jpe?g|png|gif)(\?|$)/, r => r.abort());
      if (o.nostyle) await ctx.route(/email\.html$/, r => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: it.html.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<link[^>]+>/g, '') }));
      const p = await ctx.newPage(); await p.goto(url, { waitUntil: 'load', timeout: 40000 });
      return { ctx, p, lost, over: await p.evaluate(() => document.documentElement.scrollWidth - innerWidth) };
    };
    await Promise.all([320, 360, 390, 430, 620, 640, 768, 1440].map(async w => {
      const { ctx, p, lost, over } = await open(w);
      const m = await p.evaluate(() => ({ broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.src), h: document.documentElement.scrollHeight }));
      if (over > 0) bad.push(`ширина ${w}: прокрутка вбок на ${over} px`);
      if (m.broken.length) bad.push(`ширина ${w}: битые картинки ${m.broken.slice(0, 3)}`);
      if (lost.length) bad.push(`ширина ${w}: не нашлось ${lost.slice(0, 3)}`);
      if (w === 390) notes.push(`высота на телефоне ${m.h} px`);
      await ctx.close();
    }));
    await Promise.all([['без стилей', { nostyle: 1 }], ['без картинок', { noimg: 1 }]].map(async ([n, o]) => { const { ctx, over } = await open(390, o); if (over > 0) bad.push(`${n}: прокрутка вбок на ${over} px`); await ctx.close(); }));
    // правила владельца
    const { ctx, p } = await open(390, { dpr: shots ? 2 : 1 });
    const text = await p.evaluate(() => document.body.innerText);
    const hidden = await p.evaluate(() => (document.querySelector('body > div') || {}).textContent || '');
    if (/…/.test(text)) bad.push('в тексте есть «…»: ' + text.match(/.{0,40}…/)[0]);
    if (COUNT.test(hidden)) bad.push('счётчики в строке под темой: ' + hidden.trim().slice(0, 80));
    if (shots) await p.screenshot({ path: path.join(shots, `letter-${path.basename(it.dir)}.png`), fullPage: true });
    await ctx.close();
    // вес: Gmail обрезает письма длиннее 102 КБ
    const kb = Buffer.byteLength(it.html) / 1024, srcs = [...new Set([...it.html.matchAll(/<img [^>]*?src="([^"]+)"/g)].map(m => m[1]))];
    const size = srcs.reduce((s, u) => { const q = u.replace('https://dataist.ai/', ''), f = q.startsWith(it.base + '/') ? path.join(it.dir, q.slice(it.base.length + 1)) : path.join(__dirname, '../..', q); return s + (fs.existsSync(f) ? fs.statSync(f).size : 0); }, 0);
    notes.push(`письмо ${kb.toFixed(0)} КБ, картинки ${(size / 1e6).toFixed(1)} МБ (${srcs.length} шт., гифок ${srcs.filter(s => s.endsWith('.gif')).length})`);
    if (kb > 100) bad.push(`письмо ${kb.toFixed(0)} КБ: Gmail обрежет всё после 102 КБ`);
    report('письмо ' + it.name, bad, notes);
  }));
  await b.close();
})();
