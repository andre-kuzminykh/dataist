#!/usr/bin/env node
/* Квартальный отчёт в браузере: обложка и проверка вёрстки.

   node scripts/quarterly_view.js cover 2026Q4          нарисовать cover.jpg для RU и EN
   node scripts/quarterly_view.js check 2026Q4 [папка]  открыть обе страницы на ширине 360, 768 и 1440
                                                        в светлой и тёмной теме и проверить, что нет
                                                        прокрутки вбок, ошибок и пустых графиков;
                                                        в папку, если она указана, кладутся снимки экрана

   Обложка — quarterly/cover.html, её числа — из quarterly/<квартал>/charts.json (блок cover)
   и claims.json. Нужен Playwright с Chromium: npm i playwright && npx playwright install chromium. */
'use strict';
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const [cmd, quarter, outDir] = process.argv.slice(2);
if (!['cover', 'check'].includes(cmd) || !/^\d{4}Q[1-4]$/.test(quarter || '')) {
  console.error('Запуск: node scripts/quarterly_view.js cover|check 2026Q4 [папка для снимков]');
  process.exit(2);
}
const base = path.join(ROOT, 'quarterly', quarter);
const json = f => JSON.parse(fs.readFileSync(path.join(base, f), 'utf8'));
const slug = lang => /^slug:\s*(\S+)/m.exec(fs.readFileSync(path.join(base, `report.${lang}.md`), 'utf8'))[1];
const pageDir = lang => path.join(ROOT, 'technology', lang === 'en' ? 'en' : '', slug(lang));

async function cover(browser) {
  const spec = json('charts.json').charts.cover, claims = json('claims.json').claims;
  const html = fs.readFileSync(path.join(ROOT, 'quarterly', 'cover.html'), 'utf8');
  for (const lang of ['ru', 'en']) {
    const page = await browser.newPage({ viewport: { width: 1672, height: 941 }, deviceScaleFactor: 1 });
    const data = {
      quarter, lang, title: spec['title_' + lang], foot: spec['foot_' + lang],
      sides: spec.sides.map(s => ({ label: s[lang], value: Math.round(claims[s.claim].value) })),
    };
    await page.addInitScript(d => { window.COVER = d; }, data);
    await page.route('https://cover.local/', r => r.fulfill({ contentType: 'text/html', body: html }));
    await page.goto('https://cover.local/');
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    const file = path.join(pageDir(lang), 'cover.jpg');
    fs.mkdirSync(path.dirname(file), { recursive: true });
    await page.screenshot({ path: file, type: 'jpeg', quality: 88 });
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

async function check(browser) {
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
    const m = await page.evaluate(() => {
      const W = document.documentElement.clientWidth, wide = [];
      document.querySelectorAll('main *').forEach(e => {
        if (e.closest('.tw,.rb-rail,details:not([open]),svg')) return;
        const r = e.getBoundingClientRect();
        if (r.width && (r.right > W + 1 || r.left < -1)) wide.push(e.className || e.tagName);
      });
      const clip = [...document.querySelectorAll('.br-v,.st-v,.pv,.crb b,.chip,.cb em')].filter(e => e.scrollWidth > e.clientWidth + 2 && e.clientWidth).map(e => e.textContent.trim());
      return {
        scroll: document.documentElement.scrollWidth - W, wide: [...new Set(wide)].slice(0, 5), clip: clip.slice(0, 5),
        pulse: (document.querySelector('.pulse canvas') || {}).offsetHeight || 0,
        empty: [...document.querySelectorAll('.fig')].filter(f => f.offsetHeight < 80).length,
        noTable: [...document.querySelectorAll('figure.fig:not(.calc)')].filter(f => !f.querySelector('table')).length,
        calc: (document.querySelector('[data-o="res"]') || {}).textContent,
      };
    });
    if (m.scroll > 0) fail(`страница шире экрана на ${m.scroll}px`);
    if (m.wide.length) fail('выходят за край: ' + m.wide.join(', '));
    if (m.clip.length) fail('не помещаются: ' + m.clip.join(' | '));
    if (m.pulse < 150) fail('график новостей не нарисован');
    if (m.empty) fail(`пустых карточек: ${m.empty}`);
    if (m.noTable) fail(`графиков без таблицы: ${m.noTable}`);
    if (!m.calc) fail('калькулятор не считает');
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
    console.log(name, bad.some(b => b.startsWith(name + ':')) ? 'есть замечания' : 'ок', `· график новостей ${m.pulse}px · ${m.calc}`);
    await ctx.close();
  };
  // по четыре варианта сразу: так вся проверка занимает меньше минуты
  await Promise.all([0, 1, 2, 3].map(async () => { while (variants.length) await one(variants.shift()); }));
  srv.close();
  console.log(bad.length ? '\n' + bad.join('\n') : '\nВёрстка в порядке: 12 вариантов из 12');
  process.exitCode = bad.length ? 1 : 0;
}

(async () => {
  const browser = await chromium.launch();
  try { await (cmd === 'cover' ? cover : check)(browser); } finally { await browser.close(); }
})();
