// Общий помощник проверок: собранный выпуск открывается так, будто он уже на dataist.ai.
// Адреса https://dataist.ai/… отдаются из файлов репозитория, картинки выпуска — из его папки, остальные хосты (кроме шрифтов) обрываются.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const MIME = { '.html': 'text/html; charset=utf-8', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.gif': 'image/gif', '.mp4': 'video/mp4', '.json': 'application/json', '.svg': 'image/svg+xml', '.webp': 'image/webp' };

// папка выпуска → адрес, под которым она собрана (--base-url)
function issue(dir) {
  const d = path.resolve(dir), html = fs.readFileSync(path.join(d, 'email.html'), 'utf8');
  const m = html.match(/https:\/\/dataist\.ai\/([^"'\s]*?)\/img\//);
  return { dir: d, name: path.relative(process.cwd(), d) || d, html, base: m ? m[1] : 'digest/' + path.basename(d) };
}

async function wire(ctx, it, lost = []) {
  await ctx.route('**/*', async r => {
    const u = new URL(r.request().url());
    if (/^(data|blob|about):/.test(u.protocol)) return r.continue();
    if (/googleapis\.com$|gstatic\.com$/.test(u.hostname)) return r.continue();
    if (u.hostname !== 'dataist.ai') { lost.push(u.href.slice(0, 90)); return r.abort(); }
    const q = decodeURIComponent(u.pathname).slice(1);
    let p = q.startsWith(it.base + '/') ? path.join(it.dir, q.slice(it.base.length + 1)) : path.join(ROOT, q);
    if (p.endsWith('/')) p += 'index.html';
    if (!fs.existsSync(p) || !fs.statSync(p).isFile()) { lost.push(u.pathname); return r.fulfill({ status: 404, body: '' }); }
    // видео просят кусками: без ответа 206 оно не проигрывается
    const b = fs.readFileSync(p), type = MIME[path.extname(p).toLowerCase()] || 'application/octet-stream', m = /bytes=(\d+)-(\d*)/.exec(r.request().headers().range || '');
    if (!m) return r.fulfill({ status: 200, contentType: type, body: b });
    const s = +m[1], e = m[2] ? +m[2] : b.length - 1;
    return r.fulfill({ status: 206, headers: { 'content-type': type, 'accept-ranges': 'bytes', 'content-range': `bytes ${s}-${e}/${b.length}` }, body: b.subarray(s, e + 1) });
  });
  return lost;
}

// аргументы: папки выпусков и --shots <папка для снимков>
function args() {
  const a = process.argv.slice(2), i = a.indexOf('--shots'), shots = i >= 0 ? a.splice(i, 2)[1] : null;
  if (shots) fs.mkdirSync(shots, { recursive: true });
  return { dirs: a.length ? a : ['digest/preview/ru', 'digest/preview/en'], shots };
}

function report(name, bad, notes = []) {
  notes.forEach(n => console.log('  ' + n));
  bad.forEach(n => console.log('  ✗ ' + n));
  console.log(`${bad.length ? '✗' : '✓'} ${name}: ${bad.length ? 'замечаний ' + bad.length : 'всё в порядке'}\n`);
  if (bad.length) process.exitCode = 1;
}

module.exports = { chromium, wire, issue, args, report, fs, path };
