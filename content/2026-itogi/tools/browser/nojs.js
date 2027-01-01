/* страница без скриптов и печать в PDF: снимки посмотреть глазами */
const { chromium } = require('playwright'); const { OUT, PAGE, ROOT } = require('./env');
(async () => { const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 390, height: 844 }, javaScriptEnabled: false }); const p = await c.newPage(); await p.goto('file://' + ROOT + '/thoughts/2027-chego-zhdat-ot-ii/index.html'); await p.waitForTimeout(300); await p.screenshot({ path: OUT + '/shots/nojs.png' });
  const d = await b.newContext({ viewport: { width: 794, height: 1123 } }); const q = await d.newPage(); await q.goto(PAGE); await q.waitForTimeout(1500); await q.emulateMedia({ media: 'print' }); await q.waitForTimeout(300); await q.pdf({ path: OUT + '/shots/print.pdf', format: 'A4', printBackground: true }); 
  await b.close(); console.log('готово'); })();
