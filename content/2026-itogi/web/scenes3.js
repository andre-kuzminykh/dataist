/* ---------- сцены: деньги, облако, муха, дроби, все прогнозы, календарь, финал ---------- */

/* ---------- точка — миллиард долларов ---------- */
var CAP = [['Amazon', 220, 76], ['Alphabet', 200, 51], ['Microsoft', 170, 45], ['Meta', 140, 35]];
SC.money = function (F) {
  var d, base, cw, x0, ox, qx, qw, ax, S = 0, from = CAP.map(function (c) { var s = S; S += c[1]; return s; }), qf = [0, 76, 127, 172];
  function who(i) { return i < 220 ? 0 : i < 420 ? 1 : i < 590 ? 2 : 3; }
  function year(i) { if (i >= 730) { F.set(F.W + 9, base - L1[i] * 50, 2, 0); return; } var k = who(i), n = i - from[k]; F.set(x0 + k * cw + (n % 10) * d + d / 2, base - (n / 10 | 0) * d - d / 2, d - 1, k & 1 ? LIL : VIO); }
  function quarter(i, t) {
    var k, n; if (i >= 730) { n = i - 730; if (n >= 27) { F.set(F.W + 9, base - L1[i] * 50, 2, 0); return; } F.set(ax + (n % 3) * ox + ox / 2, base - (n / 3 | 0) * ox - ox / 2, ox - 1, n < 10 ? PEACH : OR); return; }
    k = who(i); n = i - from[k]; if (n < CAP[k][2]) { n += qf[k]; F.set(qx + (n % qw) * ox + ox / 2, base - (n / qw | 0) * ox - ox / 2, ox - 1, k & 1 ? LIL : VIO); } else F.set(L1[i] * F.W, base + 3, 1, V2);
  }
  return {
    end: 20, still: 16, reel: [{ t: 0, f: year, fly: 2.6, lag: 1.6, ord: function (i) { return i / 1024; } }, { t: 8, f: quarter, fly: 2 }], lum: .8,
    lay: function () { base = F.H - (F.tall ? 46 : 44); if (F.tall) { d = Math.floor((F.W - 26) / 43); cw = Math.floor((F.W - 14) / 4); x0 = Math.round((F.W - 4 * cw + cw - 10 * d) / 2); } else { d = 8; cw = 104; x0 = Math.round((F.W * .72 - 4 * cw + cw - 80) / 2) + 6; } ox = F.tall ? 8 : 12; qw = F.tall ? 16 : 23; qx = F.tall ? 14 : 30; ax = F.tall ? F.W - 86 : Math.round(F.W * .74); },
    under: function () { F.rect(0, base + 1, F.W, 1, V3); },
    over: function (t, b, u) {
      var a = F.tall, n = lim(t / 2.6, 0, 1);
      if (b.f === year) { CAP.forEach(function (c, k) { var x = x0 + k * cw + 5 * d; F.text(a ? c[0].slice(0, 9) : c[0], x, base + 7, LIL, { a: 'c' }); F.text(c[1], x, base + 21, WHITE, { a: 'c' }); }); var x = a ? 12 : F.W - 150, y = a ? 12 : 30; F.text(Math.round(730 * n), x, y, WHITE, { k: a ? 4 : 5 }); F.lines(a ? ['млрд $ вложат', 'за 2026 год'] : ['млрд $ вложат', 'четыре компании', 'за 2026 год'], a ? x + 92 : x, a ? y + 10 : y + 62, PALE); return; }
      F.text('третий квартал', a ? F.cx : 30, a ? 12 : 18, PALE, { a: a ? 'c' : 0 }); y = base - Math.ceil(207 / qw) * ox - (a ? 50 : 62); F.text('207', qx, y, WHITE, { k: a ? 3 : 4 }); F.text('млрд $', qx + (a ? 68 : 90), y + (a ? 18 : 28), LIL); F.text(a ? 'вложили четверо' : 'вложили Amazon, Alphabet, Microsoft и Meta', qx, base + 10, LIL);
      if (u > 1.4) { y = base - 9 * ox - (a ? 50 : 62); F.text('27', ax, y, OR, { k: a ? 3 : 4 }); F.text(a ? 'млрд' : 'млрд $', ax + (a ? 46 : 60), y + (a ? 18 : 28), PEACH); if (a) F.lines(['выручили OpenAI', 'и Anthropic'], F.W - 8, base + 10, PEACH, { a: 'r', lh: 14 }); else F.lines(['выручили', 'OpenAI и Anthropic'], ax, base + 10, PEACH, { lh: 14 }); }
    }
  };
};

/* ---------- у облака есть адрес, у адреса — соседи ---------- */
SC.cloud = function (F) {
  var CL, DC, HS, bx, by, s, hx, hy, hp, per, hs;
  (function () {
    var o = Pix(64, 34); o.disc(18, 21, 11, LIL).disc(32, 15, 14, LIL).disc(46, 21, 11, LIL).box(14, 22, 38, 11, LIL).disc(32, 16, 11, VIO).disc(19, 22, 8, VIO).disc(45, 22, 8, VIO).box(16, 22, 34, 9, VIO); CL = o.list();
    o = Pix(32, 13); o.box(0, 4, 32, 9, V4).box(0, 4, 32, 1, LIL); for (var i = 0; i < 4; i++) o.box(2 + i * 8, 1, 4, 3, V4).box(3 + i * 8, 1, 2, 1, PALE); for (i = 0; i < 6; i++) { o.box(2 + i * 5, 6, 3, 1, OR).box(2 + i * 5, 8, 3, 1, LIL).box(2 + i * 5, 10, 3, 1, LIL); } o.box(14, 9, 4, 4, 0); DC = o.list().filter(function (c) { return c[2]; }); HS = [[1, 0], [2, 0], [0, 1], [1, 1], [2, 1], [3, 1], [0, 2], [1, 2], [2, 2], [3, 2], [0, 3], [3, 3], [0, 3], [3, 3], [1, 2], [2, 2]];
  })();
  function sky(i, t) { var c = CL[i % CL.length], k = F.tall ? 4 : 7; F.set(F.cx + (c[0] - 32) * k + Math.sin(t * .8 + c[1] * .22) * 5, F.cy + (c[1] - 18) * k + Math.sin(t * .6 + c[0] * .1) * 3, k, c[2]); }
  function town(i, t) {
    var j = i - 368, h = j / 16 | 0, q, c, on; if (j < 0) { c = DC[i % DC.length]; F.set(bx + c[0] * s + s / 2, by + c[1] * s + s / 2, s, c[2]); return; }
    q = HS[j % 16]; on = t > 2.6 + h * .13; F.set(hx + (h % per) * hp + q[0] * hs + ((h / per | 0) & 1) * hp * .5, hy + (h / per | 0) * (hs * 4 + (F.tall ? 10 : 18)) + q[1] * hs, hs, !on ? V3 : h === 23 ? VIO : q[1] < 1 ? PEACH : OR);
  }
  return {
    end: 19, still: 14, reel: [{ t: 0, f: sky, fly: 1.6, lum: .5 }, { t: 4.6, f: town, fly: 2.2, spin: .15 }], lum: .8,
    lay: function () { s = F.tall ? 5 : 8; bx = Math.round(F.cx - 16 * s); per = F.tall ? 11 : 21; hs = F.tall ? 3 : 4; hp = Math.floor((F.W - 16) / (per + .5)); if (hp > 25) hp = 25; hx = Math.round((F.W - (per + .5) * hp + hp - 4 * hs) / 2) + 2; by = F.tall ? 96 : 78; hy = by + 13 * s + (F.tall ? 26 : 38); },
    under: function (t, b, u) { if (b.f === town && u > 1) { F.rect(0, by + 13 * s, F.W, 1, V3); var x = bx + 32 * s + (F.tall ? 18 : 28), y = by + (F.tall ? 6 : 12), i, r; for (i = 0; i < 14; i++) { r = i < 8 ? Math.sqrt(64 - (i - 7) * (i - 7)) : (14 - i) * 1.15; F.rect(x - r, y + i * 1.6 - (u < 1.6 ? (1.6 - u) * 120 : 0), 2 * r, 2, OR); } F.rect(x - 2, y + 8 - (u < 1.6 ? (1.6 - u) * 120 : 0), 5, 5, NIGHT, 1); } },
    over: function (t, b, u) {
      var n = 0, h, a = F.tall; if (b.f === sky) { F.text('облако', F.cx, a ? 14 : 14, PALE, { a: 'c', k: 2, n: t * 9 }); return; }
      for (h = 0; h < 41; h++) if (h !== 23 && u > 2.6 + h * .13) n++;
      F.text(u < 2.8 ? 'у облака есть адрес' : 'и соседи', F.cx, 12, PALE, { a: 'c', k: a ? 1 : 2, n: (u < 2.8 ? u : u - 2.8) * 26 }); if (u > 2.8) F.lines(wrap(n + ' из 41 голосования —\u00a0за\u00a0ограничения', a ? 30 : 60), F.cx, a ? 32 : 40, OR, { a: 'c' });
    }
  };
};

/* ---------- нервная система мухи: 4 604 нейрона, потом три ---------- */
SC.fly = function (F) {
  var LOBE = [], nx, ny, k, fx, fy, fs, TRI, R, SYN = [[0, 1, 0], [1, 2, 0], [2, 0, 1], [2, 1, 1]], NAME = ['1', '2', '3'];
  (function () { var i, a, r, l, x, y; for (i = 0; i < 1400; i++) { a = L1[i] * TAU; r = Math.sqrt(L2[i]); l = i % 7; if (l < 6) { x = (l & 1 ? 1 : -1) * 17; y = -34 + (l >> 1) * 30; LOBE.push([x + Math.cos(a) * r * 15, y + Math.sin(a) * r * 14, l]); } else LOBE.push([(L3[i] - .5) * 9, -56 + L4[i] * 118, 6]); } })();
  function dead() { var o = F.off || [0, 0, 0]; return o[0] || o[1] || o[2]; }
  function beat(t, p) { return Math.max(0, Math.sin(t * 5.2 - p * 2.094)); }
  function left(t) { return t < 4 ? 4604 : Math.max(3, Math.round(4604 * Math.pow(3 / 4604, soft((t - 4) / 8.5)))); }
  function cord(i, t, T) { var c = LOBE[i], n = left(T), al = frac(i * .6180339) * 1024 < n / 4604 * 1024 || i < 3, act = beat(T, (c[2] % 3) + (c[2] & 1) * 1.5), y = (c[1] + 56) / 118; act = Math.max(act, 1 - Math.abs(frac(T * .8) - y) * 7); F.set(nx + c[0] * k, ny + c[1] * k, 3, al ? (act > .7 ? (c[2] === 6 ? WHITE : PEACH) : act > .35 ? OR : i % 3 ? V4 : VIO) : 0); if (!al && L5[i] > .985) F.C = V2; }
  function three(i, t) {
    var j = i < 900 ? i % 3 : 3, o = F.off || [0, 0, 0], q, a, r, on, e, A, B, u;
    if (j < 3) { q = i / 3 | 0; a = q * 2.39996; r = Math.sqrt(q / 300) * R; on = o[j] ? 0 : dead() ? .15 : beat(t, j); F.set(TRI[j][0] + Math.cos(a) * r, TRI[j][1] + Math.sin(a) * r, 3, o[j] ? V2 : j === 2 ? (on > .6 ? CREAM : on > .2 ? OR : O3) : on > .6 ? WHITE : on > .2 ? LIL : V4); return; }
    e = SYN[(i - 900) % 4]; A = TRI[e[0]]; B = TRI[e[1]]; u = frac((i - 900) / 124 + (dead() ? 0 : t * .8)); a = Math.atan2(B[1] - A[1], B[0] - A[0]); r = R + 5; q = e[0] === 1 && e[1] === 2 || e[0] === 2 && e[1] === 1 ? 7 : 0; F.set(mix(A[0] + Math.cos(a) * r, B[0] - Math.cos(a) * r, u) - Math.sin(a) * q, mix(A[1] + Math.sin(a) * r, B[1] - Math.sin(a) * r, u) + Math.cos(a) * q, 2, o[e[0]] || o[e[1]] ? V2 : e[2] ? OR : LIL);
  }
  function bug(t, alive) {                                                   /* муха сверху: шаг тройками лапок */
    var s = fs, i, sd, ph, sw, x, y, g = alive ? 1 : 0, kx, ky, tx, ty; for (i = 0; i < 18; i++) { y = frac(i / 18 + (alive ? t * .16 : F.stopped || 0)) * (F.H + 20) - 10; F.rect(fx + (L1[i] - .5) * 60 * s, y, 2, 5, V2, 1); }
    for (i = 0; i < 6; i++) { sd = i & 1 ? 1 : -1; ph = (i >> 1) + (i & 1); sw = Math.sin(t * 5.2 * 1 + (ph & 1) * Math.PI) * 4.2 * g; x = fx + sd * 4 * s; y = fy + (-8 + (i >> 1) * 6) * s; kx = x + sd * 9 * s; ky = y + ((i >> 1) - 1) * 6 * s + sw * s * .5; tx = kx + sd * 7 * s; ty = ky + ((i >> 1) - .6) * 6 * s + sw * s; F.line(x, y, kx, ky, LIL); F.line(x, y + 1, kx, ky + 1, LIL); F.line(kx, ky, tx, ty, VIO); F.line(kx, ky + 1, tx, ty + 1, VIO); }
    oval(fx, fy + 10 * s, 5.4 * s, 11 * s, V4); oval(fx, fy - 4 * s, 5.8 * s, 7 * s, VIO); oval(fx, fy - 14 * s, 5 * s, 4 * s, LIL); oval(fx - 4 * s, fy - 15 * s, 2.4 * s, 3 * s, OR); oval(fx + 4 * s, fy - 15 * s, 2.4 * s, 3 * s, OR); wing(-1); wing(1);
    function oval(cx, cy, rx, ry, c) { for (var j = -Math.ceil(ry); j <= ry; j++) { var w = rx * Math.sqrt(Math.max(0, 1 - j * j / ry / ry)); if (w > .4) F.rect(cx - w, cy + j, 2 * w, 1, c); } }
    function wing(d) { for (var j = 0; j < 24 * s; j++) { var w = 4.6 * s * Math.sin(Math.min(1, j / (24 * s)) * 3.1416 * .9 + .1), X = fx + d * (4 * s + j * .34); F.rect(X - (d < 0 ? w : 0), fy - 5 * s + j, w, 1, j % 3 ? 0 : V3, 1); F.rect(X + d * w - (d < 0 ? 0 : 1), fy - 5 * s + j, 1, 1, PALE); F.rect(X, fy - 5 * s + j, 1, 1, LIL); } }
  }
  return {
    end: 27, still: 22, reel: [{ t: 0, f: cord, fly: 1.5 }, { t: 13.6, f: three, fly: 1.7 }],
    lay: function () { if (F.tall) { k = 1.45; nx = Math.round(F.W * .3); ny = Math.round(F.H * .56); fx = Math.round(F.W * .76); fy = Math.round(F.H * .56); fs = 1.7; R = 21; TRI = [[nx - 34, ny - 46], [nx + 34, ny - 10], [nx - 26, ny + 52]]; } else { k = Math.min(2.2, F.H / 140); nx = Math.round(F.W * .37); ny = Math.round(F.H * .56); fx = Math.round(F.W * .79); fy = Math.round(F.H * .52); fs = F.H / 105; R = 32; TRI = [[nx - 62, ny - 58], [nx + 62, ny - 14], [nx - 46, ny + 78]]; } },
    under: function (t, b) { bug(t, !(b.f === three && dead())); },
    over: function (t, b, u) {
      var a = F.tall, n = b.f === cord ? left(t) : 3, x = a ? 10 : 18; F.text(sp(n), x, a ? 10 : 14, n < 4 ? OR : WHITE, { k: a ? 3 : 4 }); F.text(n < 4 ? 'нейрона' : n > 4000 ? 'нейрона в модели' : 'нейронов', x, a ? 48 : 62, LIL);
      F.text(b.f === three && dead() ? 'шага нет' : 'ритм шага держится', a ? F.W - 8 : fx, a ? F.H - 18 : F.H - 22, b.f === three && dead() ? OR : PALE, { a: a ? 'r' : 'c', bg: 0 });
      if (b.f === three && u > 1.5) TRI.forEach(function (p, i) { F.text(NAME[i], p[0], p[1] - 11, (F.off || [])[i] ? VIO : NIGHT, { a: 'c', k: 2 }); });
    }
  };
};

/* ---------- 585 человек и дроби: сто клеток — сто задач ---------- */
SC.fractions = function (F) {
  var two, three, d, d3, y2, y3;
  function wafA(i, t) { if (i >= 800) { F.set(L1[i] * F.W, F.H + 9, 1, 0); return; } var g = i / 400 | 0, n = (i % 400) >> 2, q = i & 3, v = [71, 77][g], on = n < v && t > 1.2 + n * .018; F.set(two[g] + (n % 10) * (2 * d + 2) + (q & 1) * d + d / 2, y2 + (9 - (n / 10 | 0)) * (2 * d + 2) + (q >> 1) * d + d / 2, d, on ? (g ? (q < 2 ? PALE : LIL) : q < 2 ? PEACH : OR) : V2); }
  function wafB(i, t) { if (i >= 900) { F.set(L1[i] * F.W, F.H + 9, 1, 0); return; } var g = i / 300 | 0, n = (i % 300) % 100, v = [65, 76, 89][g], on = n < v && t > 1.6 + n * .018; F.set(three[g] + (n % 10) * d3 + d3 / 2, y3 + (9 - (n / 10 | 0)) * d3 + d3 / 2, d3 - 2, on ? (g === 0 ? OR : g === 1 ? LIL : PALE) : V2); }
  return {
    end: 20, still: 16, reel: [{ t: 0, f: wafA, fly: 1.6 }, { t: 8, f: wafB, fly: 1.8, lum: .45 }], lum: .7,
    lay: function () { var a = F.tall, w; d = a ? 4 : 7; w = 10 * (2 * d + 2) - 2; two = [Math.round(F.W * .27 - w / 2), Math.round(F.W * .73 - w / 2)]; y2 = a ? 118 : 88; d3 = a ? Math.floor((F.W - 28) / 32) : 15; three = [1, 3, 5].map(function (j) { return Math.round(F.W * j / 6 - 5 * d3); }); y3 = a ? 122 : 84; },
    over: function (t, b, u) {
      var a = F.tall, m = Math.floor((F.W - 20) / 7), n, w, y;
      if (b.f === wafA) { w = 20 * d + 18; F.lines(wrap('помощника убрали: сколько задач решили сами', m), F.cx, 12, PALE, { a: 'c', n: u * 34 }); [71, 77].forEach(function (v, g) { n = Math.round(lim((u - 1.2) / 1.6, 0, 1) * v); F.text(n + '%', two[g] + w / 2, a ? 60 : 38, g ? LIL : OR, { a: 'c', k: a ? 4 : 3 }); F.lines(g ? ['весь путь', 'без ИИ'] : a ? ['с помощником', 'вначале'] : ['сначала с ИИ-помощником'], two[g] + w / 2, y2 + w + 10, g ? PALE : PEACH, { a: 'c' }); }); return; }
      F.lines(wrap('как просили помощника те, кому\u00a0его\u00a0дали', m), F.cx, 12, PALE, { a: 'c', n: u * 34 }); [65, 76, 89].forEach(function (v, g) { var x = three[g] + 5 * d3; n = Math.round(lim((u - 1.6) / 1.6, 0, 1) * v); F.text(n + '%', x, a ? 66 : 38, [OR, LIL, WHITE][g], { a: 'c', k: a ? 2 : 3 }); F.lines((a ? [['готовый', 'ответ'], ['только', 'подсказка'], ['не стали', 'просить']] : [['готовый ответ'], ['только подсказка'], ['не стали просить']])[g], x, y3 + 10 * d3 + 10, [PEACH, PALE, PALE][g], { a: 'c' }); F.text([189, 82, 37][g] + (a ? ' чел.' : g === 2 ? ' человек' : g ? ' человека' : ' человек'), x, y3 + 10 * d3 + (a ? 44 : 28), VIO, { a: 'c' }); });
    }
  };
};

/* ---------- все одиннадцать прогнозов: по сто точек на каждый ---------- */
var ODDS = [[85, 'без проверок', 'в США'], [80, 'Nasdaq', 'не рухнет'], [80, 'роботакси', 'опоздают'], [80, 'безработица', 'ниже 5%'], [75, 'ещё одна', 'задача'], [75, 'отдача у', 'меньшинства'], [75, 'OpenAI', 'на бирже'], [70, 'агенты на', '200 часов'], [70, 'шифрование', 'выстоит'], [20, 'ИИ учится', 'на ходу'], [10, 'ИИ сам ведёт', 'науку']];
SC.scores = function (F) {
  var cols, cw, rh, p, y0;
  function at(g) { var r = g / cols | 0, c = g % cols, last = r === Math.ceil(11 / cols) - 1 ? 11 - r * cols : cols; return [Math.round((F.W - last * cw) / 2 + c * cw + cw / 2), y0 + r * rh]; }
  function waf(i, t) { var g = i / 100 | 0, n = i % 100, o = at(g), v = ODDS[g][0], on = n < v && t > 1.4 + g * .22 + n * .008; F.set(o[0] + ((n % 10) - 4.5) * p, o[1] + 24 + (9 - (n / 10 | 0)) * p + p / 2, p - 1, on ? (v > 50 ? OR : LIL) : V2); }
  return {
    n: 1100, end: 24, still: 12, reel: [{ t: 0, f: waf, fly: 1.8 }],
    lay: function () { cols = F.tall ? 3 : 6; cw = Math.floor((F.W - 8) / cols); p = F.tall ? 5 : Math.min(7, Math.floor((F.H - 130) / 20 / 1.05)); rh = F.tall ? 112 : Math.floor((F.H - 10) / 2); y0 = F.tall ? 10 : 12; },
    over: function (t) { ODDS.forEach(function (o, g) { var q = at(g), n = lim((t - 1.4 - g * .22) / .8, 0, 1); F.text(Math.round(o[0] * n) + '%', q[0], q[1], o[0] > 50 ? WHITE : LIL, { a: 'c', k: 2 }); F.lines([o[1], o[2]], q[0], q[1] + 29 + 10 * p, PALE, { a: 'c', lh: 13 }); }); }
  };
};

SC.scores.tallH = function (w, tall) { return tall ? 462 : 0; };

/* ---------- 2027 год: точка — день ---------- */
var DATES = [[1, 1, '1 января', 'США ужесточают контроль за чипами, Нью-Йорк даёт 72 часа на сообщение об инциденте'], [3, 1, '1 марта', 'в России начинают действовать требования к национальным моделям'], [6, 21, '21–22 июня', 'мировой саммит по ИИ в Женеве'], [7, 15, 'июль', 'агенты дойдут до 200 часов, если темп METR сохранится'], [12, 2, '2 декабря', 'в ЕС включаются отложенные правила'], [12, 29, '29 декабря', 'сверяем все одиннадцать прогнозов']];
SC.calendar = function (F) {
  var DAY = [], d, cols, cw, ch, x0, y0, m, k, n, DT;
  for (m = 0; m < 12; m++) { n = new Date(Date.UTC(2027, m + 1, 0)).getUTCDate(); for (k = 1; k <= n; k++) { var w = (new Date(Date.UTC(2027, m, k)).getUTCDay() + 6) % 7, f = (new Date(Date.UTC(2027, m, 1)).getUTCDay() + 6) % 7; DAY.push([m, w, (k + f - 1) / 7 | 0, k]); } }
  DT = DATES.map(function (e) { for (var i = 0; i < 365; i++) if (DAY[i][0] === e[0] - 1 && DAY[i][3] === e[1]) return i; });
  function now(t) { var i, a = 1.8; for (i = 0; i < 6; i++) { var fr = i ? DT[i - 1] : -1, go = (DT[i] - fr) / 365 * 5 + .15; if (t < a + go) return [mix(fr, DT[i], (t - a) / go), -1]; a += go; if (t < a + 2.5) return [DT[i], i, t - a]; a += 2.5; } return [364, 5, 9]; }
  function days(i, t) { if (i >= 365) { i = i % 365; } var c = DAY[i], q = now(t), e = DT.indexOf(i), past = i <= q[0]; if (e < 0 && i === DT[2] + 1) e = 2; F.set(x0 + (c[0] % cols) * cw + c[1] * d + d / 2, y0 + (c[0] / cols | 0) * ch + c[2] * d + d / 2, d - 1, e >= 0 ? (q[1] === e && frac(t * 2) > .5 ? WHITE : past ? OR : O4) : i === Math.round(q[0]) ? WHITE : past ? VIO : V2); }
  return {
    end: 24, still: 22.5, reel: [{ t: 0, f: days, fly: 1.6 }], lum: .5,
    lay: function () { cols = F.tall ? 4 : 6; cw = Math.floor((F.W - 16) / cols); d = Math.floor((cw - (F.tall ? 6 : 16)) / 7); if (d > 10) d = 10; ch = 6 * d + (F.tall ? 22 : 24); x0 = Math.round((F.W - cols * cw + cw - 7 * d) / 2); y0 = F.tall ? 26 : 36; },
    over: function (t) { var q = now(t), i, y = y0 + Math.ceil(12 / cols) * ch + (F.tall ? 0 : 2); for (i = 0; i < 12; i++) F.text(F.tall ? MON[i] : MONTHS[i], x0 + (i % cols) * cw, y0 + (i / cols | 0) * ch - 15, LIL); if (q[1] >= 0) { F.text(DATES[q[1]][2], F.tall ? 10 : x0, y, OR, { k: F.tall ? 1 : 2, n: q[2] * 40 }); F.lines(wrap(DATES[q[1]][3], Math.floor((F.W - (F.tall ? 20 : x0 * 2)) / 7)), F.tall ? 10 : x0, y + (F.tall ? 17 : 32), PALE, { n: (q[2] - .2) * 70 }); } }
  };
};

/* ---------- финал: «верно» превращается в «почему?» ---------- */
SC.final = function (F) {
  var A, B, pa, pb, sh;
  function word(s, m) { var l = [], i, j, g, x, y; for (i = 0; i < s.length; i++) { g = glyph(s[i]); for (j = 0; j < g.length; j += 2) for (y = 0; y < m; y++) for (x = 0; x < m; x++) l.push([(i * 7 + g[j]) * m + x, g[j + 1] * m + y, i, g[j + 1]]); } l.w = (s.length * 7 - 1) * m; l.m = m; return l; }
  function put(l, p, i, t, c) { var j = Math.floor(i * l.length / N) % l.length, q = l[j]; if (l.length > 300) q = l[i % l.length]; F.set(F.cx + (q[0] - l.w / 2) * p + p / 2, F.cy - 5.5 * l.m * p + q[1] * p + p / 2 - 8, Math.max(1, p - (p > 3 ? 1 : 0)), c(q, i, t)); }
  function yes(i, t) { put(A, pa, i, t, function (q) { return q[3] < 4 ? PALE : q[3] < 7 ? LIL : VIO; }); if (t > 3.4) { F.X += Math.sin(t * 40 + i) * (t - 3.4) * 2; } }
  function why(i, t) { put(B, pb, i, t, function (q, i, t) { var hot = frac(L1[i] * 17 + Math.floor(t * 2.2 + L2[i] * 7) * .377) > .985; return hot ? WHITE : q[2] === 6 ? (q[3] < 5 ? PEACH : OR) : q[3] < 4 ? PALE : q[3] < 7 ? LIL : VIO; }); }
  return {
    end: 18, still: 12, reel: [{ t: 0, f: yes, fly: 1.6 }, { t: 5, f: why, fly: 1.9, spin: .9 }], lum: .8,
    lay: function () { sh = F.tall; F.sc.lum = sh ? .32 : .8; A = word('ВЕРНО', sh ? 2 : 3); B = word('ПОЧЕМУ?', sh ? 1 : 2); pa = Math.floor(F.W * .9 / A.w); pb = Math.floor(F.W * .94 / B.w); },
    over: function (t, b, u) { var q = u > 1.2; if (b.f === yes) F.text('Ответ уже есть.', F.cx, F.H - (sh ? 60 : 50), PALE, { a: 'c', k: sh ? 1 : 2, n: (u - 1.4) * 22 }); else if (sh) F.lines(['Миллион заплатят', 'за понимание.'], F.cx, F.H - 66, PEACH, { a: 'c', n: (u - 1.4) * 22 }); else F.text('Миллион заплатят за понимание.', F.cx, F.H - 50, PEACH, { a: 'c', k: 2, n: (u - 1.4) * 22 }); }
  };
};
