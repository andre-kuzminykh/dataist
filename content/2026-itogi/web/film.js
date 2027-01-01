/* ---------- точечное кино: 1024 точки, время превращается в кадр ----------
   Любой кадр считается только из времени, поэтому любую сцену можно остановить, перемотать или записать по кадрам */
var N = 1024, G = 6, TAU = 6.2831853;
var INK = '0b0419 1b0c3b 2e1668 46239d 6238d6 8659ff ac8eff dccfff 35121f 6b2417 a93f0d e4640b ff8c21 ffb768 ffe3c0 ffffff'.split(' ').map(function (h) { return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); }); });
var INT = INK.map(function (c) { return (255 << 24 | c[2] << 16 | c[1] << 8 | c[0]) >>> 0; });
var DARK = [0, 0, 1, 2, 3, 4, 5, 6, 0, 8, 9, 10, 11, 12, 13, 6];
var NIGHT = 1, V2 = 2, V3 = 3, V4 = 4, VIO = 5, LIL = 6, PALE = 7, O1 = 8, O2 = 9, O3 = 10, O4 = 11, OR = 12, PEACH = 13, CREAM = 14, WHITE = 15;
var GROUND = [10, 4, 24];

function frac(x) { return x - Math.floor(x); }
function lim(v, a, b) { return v < a ? a : v > b ? b : v; }
function soft(x) { x = lim(x, 0, 1); return x * x * (3 - 2 * x); }
function mix(a, b, k) { return a + (b - a) * k; }
function dim(c, n) { while (n-- > 0 && c) c = DARK[c]; return c; }
function luck(n, len) { var a = new Float32Array(len || 1400), i; for (i = 0; i < a.length; i++) a[i] = frac(Math.sin((i + n) * 12.9898 + 78.233) * 43758.5453); return a; }
var L1 = luck(0), L2 = luck(300), L3 = luck(900), L4 = luck(77), L5 = luck(500);
function sp(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
function wrap(s, max) { var out = [], l = '', n = 2; s = s.replace(/(\d) (?=[а-яё])/g, '$1\u00a0'); while (n--) s = s.replace(/(^|[\s«(])([А-Яа-яЁё]{1,2}) (?=\S)/g, '$1$2\u00a0'); s.split(' ').forEach(function (w) { if (l && (l + ' ' + w).length > max) { out.push(l); l = w; } else l = l ? l + ' ' + w : w; }); if (l) out.push(l); return out; }

/* буквы: шрифт рисуется один раз и дальше живёт как маска 7 на 17 */
var GLY = {}, gcv = document.createElement('canvas'), gcx; gcv.width = 9; gcv.height = 17; gcx = gcv.getContext('2d', { willReadFrequently: true });
function glyph(ch) {
  var g = GLY[ch], d, i, x, y; if (g) return g; gcx.clearRect(0, 0, 9, 17); gcx.font = '11px DM'; gcx.textBaseline = 'alphabetic'; gcx.fillStyle = '#fff'; gcx.fillText(ch, 1, 12); d = gcx.getImageData(0, 0, 9, 17).data; g = [];
  for (y = 0; y < 17; y++) for (x = 0; x < 9; x++) { i = 4 * (y * 9 + x) + 3; if (d[i] > 110) g.push(x - 1, y - 2); }
  if (ch === 'Э') g.push(2, 5); if (ch === 'э') g.push(2, 6);                /* в этом шрифте Э и З различаются одной точкой, добавляю вторую */
  return GLY[ch] = g;
}

/* рисунок по клеткам: примитивы, из которых собраны значки */
function Pix(w, h) {
  var a = new Uint8Array(w * h), o = {
    w: w, h: h, a: a,
    p: function (x, y, c) { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < w && y < h) a[y * w + x] = c; return o; },
    box: function (x, y, bw, bh, c) { for (var j = 0; j < bh; j++) for (var i = 0; i < bw; i++) o.p(x + i, y + j, c); return o; },
    frame: function (x, y, bw, bh, c) { o.box(x, y, bw, 1, c); o.box(x, y + bh - 1, bw, 1, c); o.box(x, y, 1, bh, c); o.box(x + bw - 1, y, 1, bh, c); return o; },
    disc: function (cx, cy, r, c, r0) { for (var y = 0; y < h; y++) for (var x = 0; x < w; x++) { var d = Math.sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)); if (d <= r && d >= (r0 || 0)) a[y * w + x] = c; } return o; },
    line: function (x1, y1, x2, y2, c, t) { var n = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), 1), i, k; for (i = 0; i <= n; i++) { k = i / n; o.box(Math.round(x1 + (x2 - x1) * k), Math.round(y1 + (y2 - y1) * k), t || 1, t || 1, c); } return o; },
    poly: function (pts, c) { for (var y = 0; y < h; y++) for (var x = 0; x < w; x++) { var inn = false; for (var i = 0, j = pts.length - 1; i < pts.length; j = i++) { var A = pts[i], B = pts[j]; if (A[1] > y !== B[1] > y && x < (B[0] - A[0]) * (y - A[1]) / (B[1] - A[1]) + A[0]) inn = !inn; } if (inn) a[y * w + x] = c; } return o; },
    word: function (s, x, y, c, k) { k = k || 1; for (var i = 0; i < s.length; i++) { var g = glyph(s[i]); for (var j = 0; j < g.length; j += 2) o.box(x + (i * 7 + g[j]) * k, y + g[j + 1] * k, k, k, c); } return o; },
    art: function (rows, x, y, map) { rows.forEach(function (r, j) { for (var i = 0; i < r.length; i++) if (map[r[i]]) o.p(x + i, y + j, map[r[i]]); }); return o; },
    list: function () { var l = []; for (var i = 0; i < a.length; i++) if (a[i]) l.push([i % w, i / w | 0, a[i]]); return l; }
  };
  return o;
}

function Film(box, make) {
  var F = { W: 0, H: 0, cx: 0, cy: 0, tall: false, X: 0, Y: 0, S: 1, C: 0, st: {} }, W = 0, H = 0, GW = 0, GH = 0, img, px, gi, gp, sum, tmp, old, sc, LUM = 1;
  var glow = document.createElement('canvas'), top = document.createElement('canvas'), gg = glow.getContext('2d'), tg = top.getContext('2d'); glow.className = 'gl'; box.appendChild(glow); box.appendChild(top);

  /* ---------- кисти ---------- */
  function light(x, y, c, q) { q *= LUM; var o = 3 * ((y / G | 0) * GW + (x / G | 0)), v = INK[c]; sum[o] += v[0] * q; sum[o + 1] += v[1] * q; sum[o + 2] += v[2] * q; }
  function rect(x, y, w, h, c, dark) {
    x = Math.round(x); y = Math.round(y); w = Math.max(1, Math.round(w)); h = Math.max(1, Math.round(h));
    var a = Math.max(0, x), b = Math.min(W, x + w), y1 = Math.min(H, y + h), v = c ? INT[c] : 0, q, o, e; y = Math.max(0, y); if (a >= b || y >= y1) return;
    for (q = y; q < y1; q++) for (o = q * W + a, e = q * W + b; o < e; o++) px[o] = v;
    if (!c || dark) return; if (b - a <= G && y1 - y <= G) { light(a + b >> 1, y + y1 >> 1, c, (b - a) * (y1 - y)); return; }
    for (q = y; q < y1; q += G) for (o = a; o < b; o += G) light(Math.min(b - 1, o + 3), Math.min(y1 - 1, q + 3), c, Math.min(G, b - o) * Math.min(G, y1 - q));
  }
  function spot(x, y, c, dark) { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; px[y * W + x] = c ? INT[c] : 0; if (c && !dark) light(x, y, c, 1); }
  function trace(xa, ya, xb, yb, c) {
    var dx = Math.abs(xb - xa), dy = -Math.abs(yb - ya), sx = xa < xb ? 1 : -1, sy = ya < yb ? 1 : -1, e = dx + dy, q, n = 0, v = INT[c]; if (!c) return;
    for (; n < 90; n++) { if (xa >= 0 && ya >= 0 && xa < W && ya < H && !px[ya * W + xa]) px[ya * W + xa] = v; if (xa === xb && ya === yb) break; q = 2 * e; if (q >= dy) { e += dy; xa += sx; } if (q <= dx) { e += dx; ya += sy; } }
  }
  function line(x1, y1, x2, y2, c, step, dark) { var n = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), 1), i; step = step || 1; for (i = 0; i <= n; i += step) spot(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, c, dark); }
  function circle(x, y, r, c, part, dark) { var n = Math.ceil(r * 6.5), i, a; for (i = 0; i < n * (part === undefined ? 1 : part); i++) { a = i / n * TAU - 1.5708; spot(x + Math.cos(a) * r, y + Math.sin(a) * r, c, dark); } }
  function frame(x, y, w, h, c, dark) { rect(x, y, w, 1, c, dark); rect(x, y + h - 1, w, 1, c, dark); rect(x, y, 1, h, c, dark); rect(x + w - 1, y, 1, h, c, dark); }
  /* слово: o.k — во сколько раз крупнее, o.a — выравнивание, o.n — сколько букв уже видно, o.bg — подложка */
  function text(s, x, y, c, o) {
    s = String(s); o = o || {}; var k = o.k || 1, w = s.length * 7 * k, i, j, g, n = o.n === undefined ? s.length : Math.min(s.length, Math.floor(o.n)), v = INT[c], a, b, q, r, gx, gy;
    if (!c || n <= 0) return w; x = Math.round(o.a === 'c' ? x - w / 2 : o.a === 'r' ? x - w : x); y = Math.round(y);
    if (o.bg !== undefined) rect(x - 3, y - 1, w + 5, 13 * k + 2, o.bg, 1);
    for (i = 0; i < n; i++) {
      g = glyph(s[i]); for (j = 0; j < g.length; j += 2) { a = x + (i * 7 + g[j]) * k; b = y + g[j + 1] * k; for (q = 0; q < k; q++) for (r = 0; r < k; r++) { gx = a + r; gy = b + q; if (gx >= 0 && gy >= 0 && gx < W && gy < H) px[gy * W + gx] = v; } }
      if (k > 1) { for (j = 0; j < g.length; j += 2) { a = x + (i * 7 + g[j]) * k + (k >> 1); b = y + g[j + 1] * k + (k >> 1); if (a >= 0 && b >= 0 && a < W && b < H) light(a, b, c, k * k * .5); } } else { a = x + i * 7 + 3; b = y + 6; if (g.length && a >= 0 && b >= 0 && a < W && b < H) light(a, b, c, g.length * .36); }
    }
    if (o.cur && n < s.length) rect(x + n * 7 * k, y + 1, 6 * k, 10 * k, c); return w;
  }
  function lines(arr, x, y, c, o) { o = o || {}; var n = o.n === undefined ? 1e9 : o.n, lh = o.lh || 15; arr.forEach(function (s, i) { if (n > 0) text(s, x, y + i * lh * (o.k || 1), c, { k: o.k, a: o.a, n: n, cur: o.cur, bg: o.bg }); n -= s.length; }); return arr.length * lh; }
  function art(p, x, y, k, c, dark) { var a = p.a, i, j; for (j = 0; j < p.h; j++) for (i = 0; i < p.w; i++) if (a[j * p.w + i]) rect(x + i * k, y + j * k, k, k, c === undefined ? a[j * p.w + i] : c, dark); }
  F.rect = rect; F.spot = spot; F.line = line; F.circle = circle; F.box = frame; F.text = text; F.lines = lines; F.art = art; F.trace = trace;
  F.set = function (x, y, s, c) { F.X = x; F.Y = y; F.S = s; F.C = c; };

  /* ---------- точка i в момент t: фигура или перелёт между фигурами ---------- */
  var A = null, B = null, first = true;
  function dust(i, t) { F.X = frac(L1[i] + t * .012 * (L2[i] - .5)) * W; F.Y = frac(L3[i] + t * .02 * (L4[i] - .6)) * H; F.S = 1; F.C = L5[i] > .8 ? V4 : V2; }
  function put(i, t) {
    var b = B, a = A, v, x, y, s, c, d, n, q; b.f(i, t - b.t, t); if (!a) return 1;
    n = b.lag === undefined ? .75 : b.lag; q = b.ord ? b.ord(i) : L4[i]; v = lim((t - b.t) / b.fly * (1 + n) - q * n, 0, 1); if (v >= 1) return 1;
    x = F.X; y = F.Y; s = F.S; c = F.C; if (a.t > b.t) a.f(i, t + sc.end - a.t, t); else a.f(i, t - a.t, t); if (v <= 0) return 0;
    if (!F.C) { F.X = x; F.Y = y - 6 * (1 - v); F.S = s; F.C = v > .5 ? c : dim(c, 2); return v; } if (!c) { F.C = v < .5 ? F.C : dim(F.C, 2); if (v > .75) F.C = 0; return v; }
    v = v < .5 ? 4 * v * v * v : 1 - Math.pow(2 - 2 * v, 3) / 2; d = Math.sin(v * 3.1416); n = (L5[i] - .5) * (b.spin === undefined ? .5 : b.spin) * d; q = F.X;
    F.X = q + (x - q) * v - (y - F.Y) * n; F.Y = F.Y + (y - F.Y) * v + (x - q) * n; F.S = Math.max(1, (F.S + (s - F.S) * v) * (1 - .4 * d)); if (v > .5) F.C = c; return v;
  }
  F.frame = function (t, dt) {
    var i, k, R = sc.reel, x, y, v, o, s; F.t = t; px.fill(0); sum.fill(0); k = R.length - 1; while (k > 0 && R[k].t > t) k--; B = R[k]; A = null;
    if (t - B.t < B.fly) A = k ? R[k - 1] : first ? { t: -9, f: dust } : R[R.length - 1]; if (k && first) first = false;
    if (sc.under) sc.under(t, B, t - B.t);
    LUM = B.lum || sc.lum || 1; for (i = 0, o = sc.n || N; i < (sc.n || N); i++) {
      put(i, t - .04); x = F.X; y = F.Y; v = put(i, t); if (!F.C) continue; o = Math.abs(F.X - x) + Math.abs(F.Y - y);
      if (o > 4 && o < 70) trace(Math.round(F.X), Math.round(F.Y), Math.round(x), Math.round(y), F.C > 7 && F.C < 14 ? O3 : V3);
      s = Math.max(1, Math.round(F.S)); rect(Math.round(F.X - s / 2), Math.round(F.Y - s / 2), s, s, F.C);
    }
    LUM = 1; if (sc.over) sc.over(t, B, t - B.t); tg.putImageData(img, 0, 0); shine(dt || 0);
  };
  function shine(dt) {
    var n = GW * GH * 3, w = 3 * GW, r, i, v, keep = dt ? Math.pow(.02, dt) : 0, a = sum, b = tmp, c;
    for (r = 0; r < 4; r++) { v = r & 1 ? w : 3; for (i = 0; i < n; i++) b[i] = .5 * a[i] + .25 * ((i >= v ? a[i - v] : 0) + (i + v < n ? a[i + v] : 0)); c = a; a = b; b = c; }
    for (r = 0, i = 0; i < n; i += 3, r += 4) for (c = 0; c < 3; c++) { v = a[i + c] / (G * G); if (v < old[i + c] * keep) v = old[i + c] * keep; old[i + c] = v; gp[r + c] = GROUND[c] + v * 1.15; }
    gg.putImageData(gi, 0, 0);
  }
  F.size = function (w, h, tall) {
    W = F.W = top.width = w; H = F.H = top.height = h; F.tall = tall; F.cx = w >> 1; F.cy = h >> 1; GW = glow.width = Math.ceil(w / G) + 1; GH = glow.height = Math.ceil(h / G) + 1; img = tg.createImageData(w, h); px = new Uint32Array(img.data.buffer);
    gi = gg.createImageData(GW, GH); gp = gi.data; for (var i = 3; i < gp.length; i += 4) gp[i] = 255; sum = new Float32Array(GW * GH * 3); tmp = new Float32Array(GW * GH * 3); old = new Float32Array(GW * GH * 3);
    if (sc.lay) sc.lay(); sc.reel.forEach(function (r) { if (r.fly === undefined) r.fly = 1.5; });
  };
  F.fresh = function () { first = true; };
  F.top = top; F.glow = glow; sc = F.sc = make(F); return F;
}
