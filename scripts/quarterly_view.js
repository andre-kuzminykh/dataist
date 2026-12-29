#!/usr/bin/env node
/* Квартальный отчёт в браузере: обложка и проверка вёрстки.

   node scripts/quarterly_view.js cover 2026Q4          нарисовать cover.jpg для RU и EN
   node scripts/quarterly_view.js check 2026Q4 [папка]  открыть обе страницы на ширине 360, 768 и 1440
                                                        в светлой и тёмной теме: нет ли прокрутки вбок,
                                                        ошибок, пустых графиков, бледного текста;
                                                        открыть карточку каждого числа на ноутбуке и телефоне;
                                                        сверить оформление с quarterly/acceptance.json (page);
                                                        в папку, если она указана, кладутся снимки экрана

   Обложка — quarterly/cover.html, её числа — из quarterly/<квартал>/charts.json (блок cover)
   и claims.json. Нужен Playwright с Chromium: npm i playwright && npx playwright install chromium. */
'use strict';
const fs = require('fs'), path = require('path'), http = require('http'), zlib = require('zlib');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const [cmd, quarter, outDir] = process.argv.slice(2);
if (!['cover', 'check'].includes(cmd) || !/^\d{4}Q[1-4]$/.test(quarter || '')) {
  console.error('Запуск: node scripts/quarterly_view.js cover|check 2026Q4 [папка для снимков]');
  process.exit(2);
}
const base = path.join(ROOT, 'quarterly', quarter);
const json = f => JSON.parse(fs.readFileSync(path.join(base, f), 'utf8'));
const front = (lang, key) => new RegExp(`^${key}:\\s*(.+)$`, 'm').exec(fs.readFileSync(path.join(base, `report.${lang}.md`), 'utf8'))[1].trim();
const slug = lang => front(lang, 'slug');
const pageDir = lang => path.join(ROOT, 'technology', lang === 'en' ? 'en' : '', slug(lang));

async function cover(browser) {
  const spec = json('charts.json').charts.cover, claims = json('claims.json').claims;
  const html = fs.readFileSync(path.join(ROOT, 'quarterly', 'cover.html'), 'utf8');
  for (const lang of ['ru', 'en']) {
    const page = await browser.newPage({ viewport: { width: 1672, height: 941 }, deviceScaleFactor: 1 });
    const data = {
      lang, kicker: front(lang, 'kicker'), title: spec['title_' + lang],
      sides: spec.sides.map(s => ({ label: s['cover_' + lang], value: Math.round(claims[s.claim].value) })),
    };
    await page.addInitScript(d => { window.COVER = d; }, data);
    await page.route('https://cover.local/', r => r.fulfill({ contentType: 'text/html', body: html }));
    await page.goto('https://cover.local/');
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    const file = path.join(pageDir(lang), 'cover.jpg');
    fs.mkdirSync(path.dirname(file), { recursive: true });
    await page.screenshot({ path: file, type: 'jpeg', quality: 90 });
    console.log(path.relative(ROOT, file), Math.round(fs.statSync(file).size / 1024) + ' КБ');
    await page.close();
  }
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.csv': 'text/csv' };
function local(url) {
  let p = path.join(ROOT, decodeURIComponent(new URL(url, 'http://x').pathname));
  if (!p.startsWith(ROOT)) return null;
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  return fs.existsSync(p) ? p : null;
}

/* Работает внутри страницы: всё, что можно посчитать по готовой вёрстке. */
function look(minContrast) {
  const W = document.documentElement.clientWidth, wide = [], pale = new Set(), fonts = new Set(), boxes = [];
  const rgb = c => { const v = (c.match(/[\d.]+/g) || [0, 0, 0, 0]).map(Number); return v.length < 4 ? [...v, 1] : v; };
  const lum = c => c.slice(0, 3).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
  const under = e => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > .99) return c; } return [255, 255, 255, 1]; };
  const page = under(document.body).join();
  document.querySelectorAll('body *').forEach(e => {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (!r.width || !r.height || s.visibility === 'hidden') return;
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())) {
      fonts.add(s.fontFamily);
      const a = lum(rgb(e.closest('svg') ? s.fill : s.color)), b = lum(under(e)), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
      if (k < minContrast) pale.add(`${e.className.baseVal || e.className || e.tagName} ${k.toFixed(1)}`);
    }
    if (!e.closest('main') || e.closest('svg')) return;
    if (!e.closest('.tw,details:not([open])') && (r.right > W + 1 || r.left < -1)) wide.push(e.className || e.tagName);
    // карточка — крупный блок с рамкой с трёх сторон или с собственной заливкой
    const sides = ['Top', 'Right', 'Bottom', 'Left'].filter(k => parseFloat(s[`border${k}Width`]) > 0).length, fill = rgb(s.backgroundColor);
    if (r.width > 160 && r.height > 40 && (sides > 2 || fill[3] > 0 && fill.join() !== page)) boxes.push(e.className || e.tagName);
  });
  const clip = [...document.querySelectorAll('.br-v,.br-l,.st-v,.st-l,.ind td,.rows .n,.rows .d')].filter(e => e.scrollWidth > e.clientWidth + 2 && e.clientWidth).map(e => e.textContent.trim());
  const some = a => [...new Set(a)].slice(0, 5);
  return {
    scroll: document.documentElement.scrollWidth - W, wide: some(wide), clip: some(clip), pale: some(pale), fonts: fonts.size, boxes: some(boxes),
    height: document.documentElement.scrollHeight,
    pulse: (document.querySelector('.pulse canvas') || {}).offsetHeight || 0,
    empty: [...document.querySelectorAll('.fig')].filter(f => f.offsetHeight < 80).length,
    noTable: [...document.querySelectorAll('.fig')].filter(f => f.querySelector('svg,canvas') && !f.querySelector('table')).length,
  };
}

/* Работает внутри страницы: открыть карточку каждого числа и посмотреть, целиком ли она на экране. */
async function cards() {
  const pop = document.querySelector('#pop'), all = JSON.parse(document.querySelector('#claims').textContent), bad = new Set();
  const touch = matchMedia('(hover: none)').matches, links = [...document.querySelectorAll('a.c[data-c]')];
  document.querySelectorAll('details:not([data-reg])').forEach(d => { d.open = true; });
  for (const a of links) {
    const id = a.getAttribute('data-c');
    a.scrollIntoView({ block: 'center', behavior: 'instant' });
    a.dispatchEvent(touch ? new MouseEvent('click', { bubbles: true, cancelable: true }) : new FocusEvent('focus'));
    await new Promise(r => requestAnimationFrame(r));
    const r = pop.getBoundingClientRect(), v = pop.querySelector('.v');
    if (!pop.classList.contains('on') || !v || v.textContent !== all[id][0] || !pop.querySelector('.l a')) bad.add(id + ' не открылась');
    else if (r.left < -1 || r.top < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1) bad.add(id + ' не помещается на экран');
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
  }
  return { n: links.length, bad: [...bad] };
}

async function check(browser) {
  const rules = JSON.parse(fs.readFileSync(path.join(ROOT, 'quarterly', 'acceptance.json'), 'utf8')).page;
  const srv = http.createServer((q, r) => {
    const f = local(q.url);
    r.writeHead(f ? 200 : 404, { 'Content-Type': TYPES[f ? path.extname(f) : ''] || 'text/plain' });
    f ? fs.createReadStream(f).pipe(r) : r.end();
  }).listen(0);
  const port = srv.address().port, bad = [];
  if (outDir) fs.mkdirSync(outDir, { recursive: true });
  const variants = ['ru', 'en'].flatMap(lang => [360, 768, 1440].flatMap(width => ['light', 'dark'].map(theme => ({ lang, width, theme }))));
  const one = async ({ lang, width, theme }) => {
    const name = `${lang}-${width}-${theme}`, errs = [], fail = m => bad.push(`${name}: ${m}`);
    const ctx = await browser.newContext({ viewport: { width, height: width < 700 ? 740 : 900 }, colorScheme: theme, deviceScaleFactor: 1, hasTouch: width < 700, isMobile: width < 700 });
    const page = await ctx.newPage();
    page.on('pageerror', e => errs.push(String(e)));
    page.on('console', m => m.type() === 'error' && !/Failed to load resource/.test(m.text()) && errs.push(m.text()));
    // картинки сайта берём из репозитория, остальное наружу не ходит
    await page.route(/^https:\/\//, r => {
      const f = r.request().url().startsWith('https://dataist.ai/') && local(r.request().url());
      return f ? r.fulfill({ path: f }) : r.abort();
    });
    await page.goto(`http://127.0.0.1:${port}/${path.relative(ROOT, pageDir(lang))}/`, { waitUntil: 'load' });
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 600) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 15)); }
    });
    // данные графика новостей догружаются, когда до него долистали
    await page.evaluate(() => { const p = document.querySelector('.pulse'); p && p.scrollIntoView({ behavior: 'instant' }); });
    await page.waitForFunction(() => (document.querySelector('.pulse canvas') || {}).offsetHeight > 0, null, { timeout: 5000 }).catch(() => {});
    await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
    const m = await page.evaluate(look, rules.text_contrast);
    if (m.scroll > 0) fail(`страница шире экрана на ${m.scroll}px`);
    if (m.wide.length) fail('выходят за край: ' + m.wide.join(', '));
    if (m.clip.length) fail('не помещаются: ' + m.clip.join(' | '));
    if (m.pale.length) fail(`контраст ниже ${rules.text_contrast}: ` + m.pale.join(', '));
    if (m.fonts > rules.font_families) fail(`шрифтов: ${m.fonts}`);
    if (m.boxes.length > rules.boxes) fail('карточки и рамки: ' + m.boxes.join(', '));
    if (m.pulse < 150) fail('график новостей не нарисован');
    if (m.empty) fail(`пустых графиков: ${m.empty}`);
    if (m.noTable) fail(`рисунков без таблицы: ${m.noTable}`);
    // калькулятор отвечает на движение ползунка, таблица источников собирается, когда её открывают
    const res = page.locator('.res'), before = await res.textContent();
    await page.locator('[data-i="w"]').fill('90');
    if (!before || before === await res.textContent()) fail('калькулятор не считает');
    await page.locator('details[data-reg] > summary').click();
    await page.waitForSelector('details[data-reg] tbody tr', { timeout: 3000 }).catch(() => {});
    const rows = await page.locator('details[data-reg] tbody tr').count(), want = Object.keys(json('claims.json').claims).length;
    if (rows !== want) fail(`в таблице источников ${rows} строк вместо ${want}`);
    await page.locator('details[data-reg] > summary').click();
    const link = page.locator('a.c[data-c]').first();
    await link.scrollIntoViewIfNeeded();
    width < 700 ? await link.tap() : await link.hover();
    await page.waitForTimeout(350);
    const box = await page.locator('#pop').boundingBox();
    if (!box || box.x < 0 || box.x + box.width > width + 1) fail('карточка числа не открылась или вышла за экран');
    if (errs.length) fail('ошибки: ' + errs.slice(0, 3).join(' | '));
    if (outDir) {
      if (width < 700 || theme === 'light') await page.screenshot({ path: path.join(outDir, name + '-pop.png') });
      await page.keyboard.press('Escape');
      await page.screenshot({ path: path.join(outDir, name + '.png'), fullPage: true });
    }
    console.log(name, bad.some(b => b.startsWith(name + ':')) ? 'есть замечания' : 'ок');
    await ctx.close();
  };
  // по четыре варианта сразу: так вся проверка занимает меньше минуты
  await Promise.all([0, 1, 2, 3].map(async () => { while (variants.length) await one(variants.shift()); }));
  for (const lang of ['ru', 'en']) {
    const html = fs.readFileSync(path.join(pageDir(lang), 'index.html'), 'utf8'), fail = m => bad.push(`${lang}: ${m}`);
    const css = [...html.matchAll(/<style>[\s\S]*?<\/style>|style="[^"]*"/g)].join('\n'), extra = rules.banned_css.filter(x => css.includes(x));
    if (extra.length) fail('лишнее оформление: ' + extra.join(' '));
    const kb = zlib.gzipSync(html).length / 1024;
    if (kb > rules.html_gzip_kb) fail(`страница в сжатом виде ${kb.toFixed(0)} КБ, можно ${rules.html_gzip_kb}`);
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    await page.goto(`http://127.0.0.1:${port}/${path.relative(ROOT, pageDir(lang))}/`, { waitUntil: 'load' });
    await page.evaluate(() => document.querySelector('.pulse').scrollIntoView({ behavior: 'instant' }));
    await page.waitForSelector('.pulse canvas', { timeout: 5000 }).catch(() => {});
    const height = await page.evaluate(() => document.documentElement.scrollHeight);
    if (height > rules.height_1280) fail(`высота ${height}px при ширине 1280, можно ${rules.height_1280}`);
    console.log(`${lang}: высота ${height}px из ${rules.height_1280}, в сжатом виде ${kb.toFixed(0)} КБ из ${rules.html_gzip_kb}`);
    await page.close();
    for (const [where, opt] of [['ноутбук', { viewport: { width: 1280, height: 720 } }], ['телефон', { viewport: { width: 390, height: 740 }, hasTouch: true, isMobile: true }]]) {
      const p = await browser.newPage(opt);
      await p.goto(`http://127.0.0.1:${port}/${path.relative(ROOT, pageDir(lang))}/`, { waitUntil: 'load' });
      const r = await p.evaluate(cards);
      if (r.bad.length) fail(`${where}, карточки чисел: ` + r.bad.slice(0, 8).join(', '));
      console.log(`${lang}: ${where}, карточек на экране целиком ${r.n - r.bad.length} из ${r.n}`);
      await p.close();
    }
  }
  srv.close();
  console.log(bad.length ? '\n' + bad.join('\n') : '\nВёрстка в порядке: 12 вариантов из 12');
  process.exitCode = bad.length ? 1 : 0;
}

(async () => {
  const browser = await chromium.launch();
  try { await (cmd === 'cover' ? cover : check)(browser); } finally { await browser.close(); }
})();
