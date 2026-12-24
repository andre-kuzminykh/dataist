// Проверка веб-газеты. Из корня репозитория:
//   node digest/checks/gazette.js digest/preview/ru digest/preview/en [--shots папка]
// Смотрит: ширины 320–1920, что после анимаций всё раскрылось и текст не изменился, вид с отключённой анимацией, плавность на слабом процессоре.
const { chromium, wire, issue, args, report, path } = require('./lib.js');
const { dirs, shots } = args();

const settle = async (p, step = 400) => {                       // дождаться первого экрана, пролистать до конца, дать анимациям доиграть
  await p.waitForSelector('html.ready', { state: 'attached', timeout: 8000 }).catch(() => {}); await p.waitForTimeout(600);
  await p.evaluate(async s => { for (let y = 0; y < document.documentElement.scrollHeight; y += s) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 120)); } }, step);
  await p.waitForTimeout(6500);
};
const leftovers = () => {                                       // что осталось прозрачным, сдвинутым или обрезанным
  const out = [], name = e => (e.className && e.className.baseVal === undefined ? '.' + String(e.className).trim().replace(/\s+/g, '.') : e.tagName) + ' «' + e.textContent.trim().slice(0, 30) + '»';
  for (const e of document.querySelectorAll('main .rv, main .rv *')) {
    if (!e.textContent.trim() || e.closest('svg,[aria-hidden=true],[hidden]') || !e.getClientRects().length) continue;
    const s = getComputedStyle(e);
    if (+s.opacity < .99) out.push('прозрачно: ' + name(e));
    if (s.transform !== 'none' && !/^matrix\(1, 0, 0, 1, 0, 0\)$/.test(s.transform)) out.push('сдвинуто: ' + name(e));
    if (/inset\([^)]*(100|50)%/.test(s.clipPath)) out.push('обрезано: ' + name(e));
  }
  return { out: [...new Set(out)], hidden: document.querySelectorAll('main .rv:not(.in)').length };
};
const texts = root => [...root.querySelectorAll('main h3, main article p')].map(e => e.textContent.replace(/\s+/g, ' ').trim()).filter(Boolean);

(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const dir of dirs) {
    const it = issue(dir), bad = [], notes = [], url = `https://dataist.ai/${it.base}/index.html`;
    const open = async (w, o = {}) => {
      const ctx = await b.newContext({ viewport: { width: w, height: w < 700 ? 844 : 900 }, reducedMotion: o.still ? 'reduce' : 'no-preference', colorScheme: 'light', deviceScaleFactor: shots ? 2 : 1 }), errs = [];
      await wire(ctx, it); const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message));
      await p.goto(url, { waitUntil: 'load', timeout: 40000 }); return { ctx, p, errs };
    };
    const over = p => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    await Promise.all([320, 390, 768, 1024, 1440, 1920].map(async w => {
      const { ctx, p, errs } = await open(w); await settle(p);
      const o = await over(p); if (o > 0) bad.push(`ширина ${w}: прокрутка вбок на ${o} px`);
      const m = await p.evaluate(leftovers); if (m.hidden) bad.push(`ширина ${w}: не раскрылось блоков ${m.hidden}`);
      m.out.slice(0, 4).forEach(x => bad.push(`ширина ${w}: ${x}`));
      if (errs.length) bad.push(`ширина ${w}: ошибка скрипта ${errs[0]}`);
      if (w === 390 || w === 1440) {
        const [was, now] = await p.evaluate(async t => { const f = eval('(' + t + ')'); return [f(new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html')), f(document)]; }, texts.toString());
        const lost = was.filter(x => !now.includes(x)); if (lost.length) bad.push(`ширина ${w}: текст изменился после эффектов: ${lost[0].slice(0, 60)}`);
        const cut = await p.evaluate(() => (document.body.innerText.match(/.{0,40}…/) || [])[0]); if (cut) bad.push(`ширина ${w}: в тексте есть «…»: ${cut}`);
        if (shots) await p.screenshot({ path: path.join(shots, `gazette-${path.basename(it.dir)}-${w}.png`), fullPage: true });
      }
      await ctx.close();
    }));
    // отключённая анимация: всё видно сразу, у рекламы — кадр, а не чёрный прямоугольник
    await Promise.all([390, 1440].map(async w => {
      const { ctx, p } = await open(w, { still: 1 }); await p.waitForTimeout(900);
      const m = await p.evaluate(leftovers); m.out.slice(0, 3).forEach(x => bad.push(`анимация отключена, ${w}: ${x}`));
      const t = await p.locator('video').evaluateAll(v => v.filter(x => x.getClientRects().length).map(x => x.currentTime));
      if (t.some(x => x > 0)) bad.push(`анимация отключена, ${w}: ролик успел начаться и застыл (на первых долях секунды он чёрный)`);
      await ctx.close();
    }));
    // плавность: кадров в секунду при процессоре вчетверо медленнее; без видеокарты цифры ниже, чем на телефоне, — сравнивать «было/стало»
    const { ctx, p } = await open(390); const cdp = await ctx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 }); const fps = [];
    for (const [n, s] of [['Лаборатория', '#research'], ['Академия', '#edu'], ['Нейроний', '.band']]) if (await p.locator(s).count())
      fps.push(n + ' ' + await p.evaluate(async q => { document.querySelector(q).scrollIntoView({ behavior: 'instant' }); let k = 0, t0 = performance.now(); await new Promise(r => requestAnimationFrame(function f(t) { k++; t - t0 < 2500 ? requestAnimationFrame(f) : r(); })); return Math.round(k / 2.5); }, s));
    notes.push('кадров в секунду (процессор ×4 медленнее): ' + fps.join(', ')); await ctx.close();
    report('газета ' + it.name, bad, notes);
  }
  await b.close();
})();
