/* ничего не вылезает за край экрана, справки раскрыты */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env');
(async () => { const b = await chromium.launch(); for (const w of [320, 330, 360, 390, 700]) { const c = await b.newContext({ viewport: { width: w, height: 700 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }); const p = await c.newPage();
  await p.goto(PAGE); await p.waitForTimeout(400);
  console.log(w, JSON.stringify(await p.evaluate(() => { document.querySelectorAll('details').forEach(d => d.open = true); const W = document.documentElement.clientWidth, o = []; document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.right > W + .5) { let q = e, clip = false; while (q = q.parentElement) { const s = getComputedStyle(q); if (/hidden|clip|auto|scroll/.test(s.overflowX) && q !== document.body && q !== document.documentElement) { clip = true; break; } } if (!clip) o.push([e.tagName, e.className, r.right.toFixed(1), (e.textContent || '').slice(0, 60)]); } }); return [document.documentElement.scrollWidth, W, o.slice(0, 8)]; })));
  await c.close(); } await b.close(); })();
