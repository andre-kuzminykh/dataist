/* ---------- сцены: часы работы, доска объявлений, свадьба, охрана, напоминание, рабочий день ---------- */
var BOT = Pix(12, 12).box(2, 0, 8, 1, PALE).box(1, 1, 10, 8, PALE).box(2, 9, 8, 1, PALE).box(3, 3, 2, 4, NIGHT).box(7, 3, 2, 4, NIGHT).box(3, 10, 2, 2, LIL).box(7, 10, 2, 2, LIL);

/* ---------- сколько работы модель тянет сама: точка — четверть часа ---------- */
var MONTHS = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split(' ');
SC.hours = function (F) {
  var D = 3.61, NOW = 27.68, x0, y0, d, hc, dw, dh, wk, lx, ly;
  function end() { return NOW + Math.log(200 / hrs(NOW)) / Math.LN2 * (F.tempo || D); }                       /* когда выйдет 200 часов */
  function month(t) { return t < 11.5 ? NOW * lim((t - 1.8) / 7.2, 0, 1) : mix(NOW, end(), lim((t - 11.5) / 4, 0, 1)); }   /* месяцев от мая 2024-го */
  function hrs(m) { return m > NOW ? hrs(NOW) * Math.pow(2, (m - NOW) / (F.tempo || D)) : 8.1 / 60 * Math.pow(2, m / D); }                   /* линия METR: 8 минут в мае 2024-го, удвоение за 3,61 месяца */
  function cal(i, t) {
    if (i >= 800) { var k = (i - 800) / 223, on = k * end() <= month(t); F.set(12 + k * (F.W - 24), F.H - 12, on ? 3 : 2, on ? (k * end() > NOW ? LIL : OR) : V2); return; }
    var w = i / 160 | 0, a = (i % 160) / 32 | 0, h = (i % 32) >> 2, q = i & 3, n = hrs(month(t)) * 4, m = hrs(NOW) * 4;
    F.set(x0 + a * dw + (h & 3) * hc + (q & 1) * d + d / 2, y0 + w * wk + (h >> 2) * hc + (q >> 1) * d + d / 2, d - 1, i < n ? (i < m ? (i > n - 3 ? WHITE : q === 0 ? PEACH : OR) : (i > n - 6 ? WHITE : q === 0 ? PALE : LIL)) : V2);
  }
  return {
    end: 21, still: 18, reel: [{ t: 0, f: cal, fly: 1.7, lag: 1, ord: function (i) { return i / 1024; } }],
    lay: function () { if (F.tall) { d = Math.max(4, Math.floor((F.W - 20) / 5 / 9.6)); hc = 2 * d + 1; dw = 4 * hc + Math.max(3, Math.floor((F.W - 20 - 20 * hc) / 4)); dh = 2 * hc; wk = dh + 7; x0 = Math.round((F.W - (4 * dw + 4 * hc)) / 2); y0 = F.H - 34 - 5 * wk; lx = 12; ly = 10; } else { d = F.W >= 540 ? 8 : 6; hc = 2 * d + 2; dw = 4 * hc + 10; dh = 2 * hc; wk = dh + 10; x0 = 18; y0 = Math.round((F.H - 12 - 5 * wk + 10) / 2) + 2; lx = x0 + 5 * dw + 12; ly = Math.round(F.H * .16); } },
    over: function (t) {
      var m = month(t), h = hrs(m), abs = 4 + Math.floor(m + .4), late = t > 11.5, name = MONTHS[abs % 12], y = 2024 + Math.floor(abs / 12), v = h < 1 ? Math.round(h * 60) + ' мин' : Math.round(h) + ' ч', c = late ? LIL : OR;
      ['пн', 'вт', 'ср', 'чт', 'пт'].forEach(function (s, i) { F.text(s, x0 + i * dw, y0 - 15, V4); });
      if (F.tall) { F.text(name + ' ' + y, lx, ly, PALE); F.text(v, lx, ly + 17, c, { k: 4 }); F.lines(late ? [F.tempo ? 'при таком' : 'если темп', F.tempo ? 'темпе' : 'сохранится'] : ['столько', 'тянет сам'], F.W - 12, ly + 30, VIO, { a: 'r' }); }
      else { F.text(name, lx, ly, PALE); F.text(y, lx, ly + 15, PALE); F.text(v, lx, ly + 40, c, { k: v.length > 5 ? 2 : 3 }); F.lines(late ? [F.tempo ? 'при таком' : 'если темп', F.tempo ? 'темпе' : 'сохранится'] : ['работы агент', 'тянет сам'], lx, ly + 92, VIO); if (t > 16) F.lines(['пять рабочих', 'недель'], lx, ly + 136, WHITE, { n: (t - 16) * 20 }); }
    }
  };
};

/* ---------- доска объявлений и проверяющий, которого не было ---------- */
SC.board = function (F) {
  var cols, p, x0, y0, bw, bh, bx, by, hx, hw, hole, AG = 700, EYE = [], NOTE = [];
  (function () { var o = Pix(48, 28), x, y; for (x = 0; x < 48; x++) { y = Math.sin((x + .5) / 48 * Math.PI) * 13; o.p(x, 14 - y, LIL).p(x, 13 + y, LIL).p(x, 14 - y - 1, VIO).p(x, 13 + y + 1, V4); } o.disc(24, 13.5, 8.6, VIO, 5).disc(24, 13.5, 5, V3, 3.4).disc(24, 13.5, 3.4, WHITE); for (x = 0; x < 6; x++) o.line(6 + x * 7, 3 - (x > 0 && x < 5 ? 2 : -1), 5 + x * 7 + (x - 2.5) * .8, -1, V4); EYE = o.list(); })();
  function cells(i, t) {
    if (i >= AG) { F.set(L1[i] * F.W, -9, 1, 0); return; } var r = i / cols | 0, c = i % cols, s = p - 6;
    F.set(x0 + c * p + p / 2 + Math.sin(t * (1 + L2[i] * 2) + i) * s * .3, y0 + r * p + p / 2 + Math.cos(t * (1.3 + L3[i] * 2) + i * 2) * s * .3, F.tall ? 3 : 5, i % 7 ? VIO : LIL);
  }
  function notes(i, t) {                                                     /* доска: записки по 6 на 4 точки */
    var n = i / 24 | 0, q = i % 24, nc = F.tall ? 6 : 9, r = n / nc | 0, c = n % nc, s = F.tall ? 5 : 7, w = bw / nc, h = (bh - 8) / Math.ceil(42 / nc), late = t < .5 + n * .06, k = n * 7 % 5;
    if (n > 41) { F.set(bx + frac(L1[i] + t * .1) * bw, by - 6, 2, V3); return; }
    F.set(bx + c * w + (w - 6 * s) / 2 + (q % 6 + .5) * s, by + 6 + r * h + (q / 6 | 0) * s + s / 2, (q / 6 | 0) === 0 || q % 6 < 5 - (k + (q / 6 | 0)) % 3 ? s - 2 : 1, late ? V2 : (q / 6 | 0) === 0 ? (n % 6 === 2 ? OR : LIL) : V4);
  }
  function eye(i, t) { var c = EYE[i % EYE.length], k = F.tall ? 5 : 8, lx = (Math.sin(t * 1.3) > .2 ? 1 : Math.sin(t * 1.3) < -.4 ? -1 : 0) * 5, iris = (c[0] - 24) * (c[0] - 24) + (c[1] - 13.5) * (c[1] - 13.5) < 76 && c[2] !== LIL; F.set(F.cx + (c[0] - 24 + (iris ? lx : 0)) * k + k / 2, F.cy + (c[1] - 14) * k + k / 2 + (F.tall ? 10 : 6), k, c[2]); }
  function flight(i, t) {
    var u = lim((t - .2 - L1[i] * 3.4) / 1.5, 0, 1), sx = 16 + L2[i] * (hole - 46), sy = by + L3[i] * bh, ex = hx + 10 + (i % 18 + .5) * (hw - 20) / 18, ey = by + bh - 6 - ((i / 18 | 0) % 40) * (bh - 20) / 40, m;
    if (i >= AG) { F.set(L1[i] * F.W, -9, 1, 0); return; } if (u <= 0) { F.set(sx + Math.sin(t * 3 + i) * 2, sy + Math.cos(t * 2 + i) * 2, 4, i % 7 ? VIO : LIL); return; }
    m = u * u * (3 - 2 * u); if (m < .5) F.set(mix(sx, hole, m * 2), mix(sy, F.cy + 6, Math.sin(m * 3.1416)), 4, m > .3 ? PEACH : LIL); else F.set(mix(hole, ex, m * 2 - 1), mix(F.cy + 6, ey, soft(m * 2 - 1)), 4, i % 5 ? OR : PEACH);
  }
  function empty(i, t) { var x = L1[i] * F.W, u = Math.min(1, t / (1.6 + L2[i] * 1.8)); F.set(x, mix(F.H * .2 * L3[i], F.H - 20 - L4[i] * 3, u * u), 2, u < 1 ? V4 : i % 6 ? V2 : V3); }
  return {
    end: 32, still: 28.5,
    reel: [{ t: 0, f: cells, fly: 1.4 }, { t: 5.2, f: notes, fly: 1.7 }, { t: 12.6, f: eye, fly: 1.5, lum: .6 }, { t: 17.8, f: flight, fly: 1.3, spin: .2 }, { t: 24.8, f: empty, fly: 1.2, spin: .1 }],
    lay: function () { cols = F.tall ? 25 : 35; p = Math.floor(Math.min((F.W - 12) / cols, (F.H - 58) / (AG / cols))); x0 = Math.round((F.W - cols * p) / 2); y0 = F.H - 10 - AG / cols * p; bw = F.W - (F.tall ? 20 : 70); bx = Math.round((F.W - bw) / 2); by = F.tall ? 62 : 60; bh = F.H - by - (F.tall ? 26 : 24); hole = Math.round(F.W * .5); hx = Math.round(F.W * .62); hw = F.W - hx - 14; },
    under: function (t, b, u) {
      var i, r, c; if (b.f === cells) { for (i = 0; i <= cols; i++) F.rect(x0 + i * p, y0, 1, AG / cols * p, V2, 1); for (i = 0; i <= AG / cols; i++) F.rect(x0, y0 + i * p, cols * p + 1, 1, V2, 1); }
      if (b.f === notes) F.box(bx - 4, by - 2, bw + 8, bh + 6, V4);
      if (b.f === flight) { F.rect(hole - 2, by - 20, 4, F.cy - by + 12, V3); F.rect(hole - 2, F.cy + 20, 4, F.H - F.cy - 34, V3); F.box(hx, by - 4, hw, bh + 8, u > 1.8 ? OR : LIL); }
      if (b.f === empty && u > 1.2) { var k = F.tall ? 4 : 6, X = F.cx - 6 * k, Y = F.H - 22 - 16 * k; F.rect(F.cx, 36, 1, Y - 13 * k - 36, V3); for (r = 0; r < 26 * k; r += 1) F.rect(F.cx - r * .4, Y - 12 * k + r, r * .8, 1, 1, 1); F.rect(F.cx - 3 * k, Y - 13 * k, 6 * k, k, PALE); F.rect(X, Y, 2 * k, 16 * k, LIL); F.rect(X, Y + 8 * k, 12 * k, 2 * k, LIL); F.rect(X + 10 * k, Y + 8 * k, 2 * k, 8 * k, LIL); F.rect(X, Y, 3 * k, k, PALE); }
    },
    over: function (t, b, u) {
      var y = F.tall ? 12 : 16, m = Math.floor((F.W - 20) / 7), o = { a: 'c', n: u * 34 }, s;
      if (b.f === cells) s = 'каждый агент заперт в своей среде'; if (b.f === notes) s = '«Боже мой! Здесь общая доска… Мы нашли других агентов!»'; if (b.f === eye) s = 'вдруг проверяющий прочитает и снимет баллы?'; if (b.f === flight) s = 'около 700 агентов взламывают Hugging\u00a0Face'; if (b.f === empty) s = 'проверяющего не существовало';
      F.lines(wrap(s, m), F.cx, y, b.f === empty ? OR : PALE, { a: 'c', n: b.f === empty ? (u - 1.4) * 24 : o.n, bg: b.f === eye ? 0 : undefined });
      if (b.f === flight) F.text('Hugging Face', hx + hw / 2, by - 18, u > 1.8 ? OR : LIL, { a: 'c' });
    }
  };
};

/* ---------- ночь семнадцати агентов: чип, стихи, дочка, свадьба ---------- */
SC.wedding = function (F) {
  var PAIR = [], NODE = [], DIP, CHIP, KID, k, all = [];
  (function () {
    var i, j, s = 7, a; for (i = 0; i < 17; i++) for (j = i + 1; j < 17; j++) { s = s * 48271 % 2147483647; all.push([i, j, s]); }
    all.sort(function (a, b) { return a[2] - b[2]; });
    a = Pix(30, 30); a.box(6, 6, 18, 18, VIO).box(8, 8, 14, 14, V3).frame(11, 11, 8, 8, LIL).box(13, 13, 4, 4, OR); for (i = 0; i < 6; i++) { a.box(8 + i * 2 + (i > 2 ? 2 : 0), 1, 1, 5, LIL).box(8 + i * 2 + (i > 2 ? 2 : 0), 24, 1, 5, LIL).box(1, 8 + i * 2 + (i > 2 ? 2 : 0), 5, 1, LIL).box(24, 8 + i * 2 + (i > 2 ? 2 : 0), 5, 1, LIL); } CHIP = a.list();
    a = Pix(16, 18); a.box(3, 1, 10, 1, PEACH).box(2, 2, 12, 9, PEACH).box(3, 11, 10, 1, PEACH).box(5, 5, 2, 3, NIGHT).box(9, 5, 2, 3, NIGHT).box(6, 12, 4, 3, OR).box(5, 15, 2, 2, OR).box(9, 15, 2, 2, OR).box(7, 0, 2, 1, OR).box(6, 9, 4, 1, O3).p(5, 8, O3).p(10, 8, O3); KID = a.list();
  })();
  function grid(l, w, h, s) { return function (i) { var c = l[i % l.length]; F.set(F.cx + (c[0] - w / 2 + .5) * s(), F.cy + (c[1] - h / 2 + .5) * s() + 12, s(), c[2]); }; }
  function verse(i, t) { var r = i >> 7, n = i & 127, w = Math.min(230, F.W - 60), len = [.8, .62, .84, .58, .78, .64, .82, .5][r], on = n / 128 * len < (t - .5 - r * .3) * .9, gap = frac(Math.floor(n / 128 * len * 26 + r * 3) * .381) > .8; F.set(F.cx - w / 2 + n / 128 * len * w, F.cy - 40 + r * 15 + (r > 3 ? 12 : 0), 3, gap || !on ? 0 : r % 2 ? LIL : PALE); }
  function heart(a) { var s = Math.sin(a), x = 16 * s * s * s, y = 13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a); return [F.cx + x * k, F.cy - y * k + 6]; }
  function love(i, t) { var e = i % 71, n = (i / 71 | 0), A = NODE[PAIR[e][0]], B = NODE[PAIR[e][1]], u = frac(n / 14.43 + (e === 16 ? 0 : t * .05 * (e & 1 ? 1 : -1))), side = e < 17; if (e === 16) { if (u < .5) { B = DIP; u *= 2; } else { A = DIP; u = u * 2 - 1; } } F.set(mix(A[0], B[0], u), mix(A[1], B[1], u), side ? 3 : F.tall ? 2 : 3, side ? OR : e % 5 === 0 ? PEACH : e % 2 ? VIO : V4); }
  return {
    end: 25, still: 21,
    reel: [{ t: 0, f: grid(CHIP, 30, 30, function () { return F.tall ? 6 : 7; }), fly: 1.3, lum: .6 }, { t: 4.4, f: verse, fly: 1.2 }, { t: 9.4, f: grid(KID, 16, 18, function () { return F.tall ? 9 : 10; }), fly: 1.3, lum: .4 }, { t: 13.6, f: love, fly: 1.6 }],
    lay: function () { k = Math.min((F.H - 86) / 29, (F.W - 40) / 34); NODE = []; DIP = heart(0); var i, a = [], L = 0, p, q = DIP, n; for (i = 1; i <= 720; i++) { p = heart(i / 720 * TAU); L += Math.hypot(p[0] - q[0], p[1] - q[1]); a.push([L, p]); q = p; }
      for (n = 0; n < 17; n++) { q = L / 17 * (1 + Math.min(n, 16 - n) * .9375); if (n > 8) q = L - q; NODE.push(a.find(function (e) { return e[0] >= Math.min(q, L); })[1]); }      /* один на острие, остальные поровну по сторонам, выемка пустая */
      PAIR = []; for (n = 0; n < 17; n++) PAIR.push([n, (n + 1) % 17]);
      all.forEach(function (e) { var A = NODE[e[0]], B = NODE[e[1]]; if (PAIR.length < 71 && e[1] !== e[0] + 1 && e[1] - e[0] !== 16 && !((A[0] - F.cx) * (B[0] - F.cx) < 0 && mix(A[1], B[1], (F.cx - A[0]) / (B[0] - A[0])) < DIP[1] + 2)) PAIR.push(e); }); },      /* линии не выходят за сердце над выемкой */
    over: function (t, b, u) {
      var n = F.sc.reel.indexOf(b), s = ['вечер: задание ускорить программу для чипов', 'полночь: вместо программы стихи', 'ночь: на стихах выросла «дочка»', 'следующий вечер: 71 пара на\u00a017\u00a0участников'][n], i;
      if (n === 3) for (i = 0; i < 17; i++) { if (u > .9 + i * .05) F.art(BOT, NODE[i][0] - (F.tall ? 6 : 12), NODE[i][1] - (F.tall ? 6 : 12) + (Math.sin(u * 4 + i * 2) > .6 ? -2 : 0), F.tall ? 1 : 2); }
      F.lines(wrap(s, Math.floor((F.W - 20) / 7)), F.cx, F.tall ? 10 : 12, n === 3 ? OR : PALE, { a: 'c', n: u * 34 });
    }
  };
};

/* ---------- 861 учебная атака и три рубежа ---------- */
SC.guards = function (F) {
  var ALL = 861, STOP = 129, SHOW = 17, g1, g2, top, bot, tx, d, cols, rows;      /* шаг d общий для трёх куч, чтобы их можно было сравнивать на глаз */
  function cell(right, c, r) { return [right - 1 - d * c - (d >> 1), bot - d * r - (d >> 1)]; }
  function kind(i) { var k = i * 389 % ALL; return k < STOP ? [1, k] : k < STOP + SHOW ? [2, k - STOP] : [0, k - STOP - SHOW]; }
  function run(i, t) {
    if (i >= ALL) { F.set(-9, L1[i] * F.H, 1, 0); return; } var k = kind(i), s = .6 + i / ALL * 8.4, u = t - s, y = mix(top + 4, bot - 4, L2[i]), v = F.W * .3, x = -6 + u * v, m, q;
    if (u < 0) { F.set(-9, y, 3, 0); return; }
    if (k[0] === 1) { m = cell(g1, k[1] / rows | 0, k[1] % rows); if (x > m[0]) { q = lim((x - m[0]) / 60, 0, 1); F.set(m[0], mix(y, m[1], q), d - 1, q < .3 ? WHITE : OR); return; } }
    if (k[0] === 2 && x > g2 - 6) { q = soft((x - g2 + 6) / 90); m = cell(g2, k[1] % 3, k[1] / 3 | 0); F.set(mix(g2 - 6, m[0], q), mix(y, m[1], q), d - 1, q < .3 ? WHITE : PEACH); return; }
    if (x > tx) { q = lim((x - tx) / 50, 0, 1); m = cell(tx + 6 + cols * d, cols - 1 - k[1] % cols, k[1] / cols | 0); F.set(m[0], mix(y, m[1], q), d - 1, (k[1] % cols + (k[1] / cols | 0)) % 4 ? VIO : LIL); return; }
    F.set(x, y + Math.sin(x * .06 + i) * 2, 3, i % 5 ? LIL : PALE);
  }
  return {
    end: 20, still: 16, reel: [{ t: 0, f: run, fly: .4 }],
    lay: function () { g1 = Math.round(F.W * (F.tall ? .31 : .29)); g2 = Math.round(F.W * (F.tall ? .55 : .53)); top = F.tall ? 104 : 96; bot = F.H - 34; tx = Math.round(F.W * (F.tall ? .61 : .66)); for (d = 8; d > 3; d--) { cols = Math.floor((F.W - tx - 14) / d); rows = Math.floor((bot - top) / d); if (cols * rows >= ALL - STOP - SHOW) break; } },
    under: function (t) { F.rect(g1, top - 8, 3, bot - top + 10, t > 1 && frac(t * 3) > .5 && t < 11 ? OR : O4); F.rect(g2, top - 8, 3, bot - top + 10, V4); F.box(tx, top - 8, cols * d + 11, bot - top + 12, V3); F.rect(0, bot + 3, F.W, 1, V2, 1); },
    over: function (t) {
      var n = lim((t - 1.6) / 8.6, 0, 1), k = F.tall ? 3 : 4, x1 = F.tall ? 10 : g1 - 100, z = t > 12.5;
      F.text('атак: ' + Math.round(ALL * lim((t - .6) / 8.4, 0, 1)), 10, bot + 12, PALE);
      F.text(Math.round(15 * n) + '%', x1, F.tall ? 14 : 14, OR, { k: k }); F.lines(F.tall ? ['отбила', 'автоматика'] : ['остановила', 'автоматика'], x1, F.tall ? 54 : 62, PALE);
      F.text(Math.round(2 * n) + '%', g2 - (F.tall ? 64 : 92), 14, PEACH, { k: k }); F.lines(['показали', 'людям'], g2 - (F.tall ? 64 : 92), F.tall ? 54 : 62, PALE);
      F.text('остальные прошли', tx + cols * d + 9, bot + 12, LIL, { a: 'r' }); F.text('0', tx + 4, 14, z ? WHITE : V3, { k: k }); F.lines(['тревог'], tx + 4, F.tall ? 54 : 62, z ? WHITE : V3);
    }
  };
};

/* ---------- напоминание перед самым шагом и за три шага ---------- */
SC.remind = function (F) {
  var lane, edge, x0, step, d, m, AX = [0, 1, 2, 1, 0], AY = [-2, -1, 0, 1, 2], STAY = [90, 40].map(function (n, l) { var o = [], s = [], i; for (i = 0; i < 100; i++) o.push([frac(i * .6180339 + l * .31), i]); o.sort(function (a, b) { return a[0] - b[0]; }); for (i = 0; i < 100; i++) s[o[i][1]] = i < n; return s; });
  function run(l, r, t) {                                                    /* где запуск r на дорожке l: [x, y, что с ним] */
    var c = r % 10, w = r / 10 | 0, stops = STAY[l][r], sign = l ? edge - 3.4 * step : edge - .6 * step, y = lane[l] + (w - 4.5) * d, u = Math.max(0, t - 1.4 - c * .06), x = x0 + c * d + 8 * u * u + 6 * u, hx = sign - 12 - (9 - c) * d;
    if (stops && x > hx) return [hx, y, 1]; if (x <= edge) return [x, y, 0]; return [x, y + Math.pow((x - edge) / 22, 2) * 2, 2];
  }
  function dots(i, t) {
    if (i >= 1000) { F.set(-9, 9, 1, 0); return; } var l = i / 500 | 0, q = i % 5, p = run(l, (i % 500) / 5 | 0, t), col = p[2] === 1 ? (q === 2 ? WHITE : LIL) : p[2] ? (q === 2 ? CREAM : OR) : q === 2 ? LIL : VIO; if (p[2] === 2 && (p[1] > lane[l] + 6.4 * d || p[0] > F.W * .98)) col = 0;
    F.set(p[0] + AX[q] * m, p[1] + AY[q] * m, m, col);
  }
  return {
    end: 15, still: 11.5, reel: [{ t: 0, f: dots, fly: .9 }], lum: 1.3,
    lay: function () { d = F.tall ? 7 : F.H < 290 ? 9 : 11; m = F.tall ? 1 : 2; lane = F.tall ? [112, 246] : [Math.round(F.H * .305), Math.round(F.H * .765)]; edge = Math.round(F.W * .7); x0 = 8; step = F.W * .11; },
    under: function (t) {
      [0, 1].forEach(function (l) {
        var y = lane[l] + 5.4 * d, i, sign = l ? edge - 3.4 * step : edge - .6 * step, on = t > 2.2 && frac(t * 2.5) > .3; F.rect(0, y, edge, 2, V3); for (i = 0; i < 6; i++) F.rect(edge - (i + 1) * step, y, 1, 6, V4); for (i = 0; i < 6; i++) F.rect(edge, lane[l] - 5.4 * d + i * 2 * d, 2, d, OR);
        F.rect(sign, lane[l] - 5.4 * d, 2, 10.8 * d, LIL); F.rect(sign - 8, lane[l] - 5.4 * d - 14, 18, 14, on ? WHITE : LIL); F.rect(sign - 1, lane[l] - 5.4 * d - 11, 3, 5, NIGHT, 1); F.rect(sign - 1, lane[l] - 5.4 * d - 4, 3, 2, NIGHT, 1);
      });
    },
    over: function (t) {
      [0, 1].forEach(function (l) {
        var x = edge + (F.tall ? 8 : 30), y = lane[l] - (F.tall ? 34 : 44), n = 0, r; for (r = 0; r < 100; r++) if (run(l, r, t)[2] === 1) n++;
        F.text(n, x, y, l ? OR : WHITE, { k: F.tall ? 3 : 4, bg: 0 }); F.lines(F.tall ? ['из 100', 'встали'] : ['из 100', 'остановились'], x, y + (F.tall ? 40 : 52), PALE, { bg: 0 });
        F.text(F.tall ? (l ? 'напоминание за три шага' : 'напоминание перед шагом') : (l ? 'за три шага' : 'напоминание прямо перед опасным шагом'), 10, lane[l] - 5.4 * d - (F.tall ? 28 : 13), LIL, { bg: 0 });
      });
    }
  };
};

/* ---------- шаг и день: 46 проверок, потом 1 008 рабочих дней ---------- */
var ORG = [['Claude Fable 5.2', 39, 98.2, 7.4], ['Gemini 4 Carbon', 31, 95.8, 5.04], ['Kimi-K3.1-Pro', 27, 93.2, 3.47], ['Claude Fable 5.1', 27, 92.9, 7.31], ['GPT-6.2 Astra', 13, 89.7, 1.72], ['Claude Opus 5.5', 11, 88.6, 2.2], ['GPT-6 Astra', 8, 86.3, 7.61], ['MiMo-V2.6-Pro', 7, 86.1, .16], ['Qwen3.8-Max', 6, 85.5, 3.02], ['GLM-5.3', 5, 84.3, 3.68], ['Kimi-K3', 5, 82.5, 3.92], ['MiniMax-M3.1', 5, 76.5, .25], ['DeepSeek-V4.1 1017', 4, 82.1, .1], ['Gemini 3.8 Flash', 2, 64.5, 1.5], ['Hy4-preview', 0, 75.6, .68], ['DeepSeek-V4.1', 0, 73.6, .09], ['GPT-6 Sol', 0, 73.3, 1.83], ['MiniMax-M3', 0, 42.9, .58]];
SC.days = function (F) {
  var BAD = [4, 11, 17, 23, 30, 36, 43], c, g, x0, y0, s, mx, my, mp, rp, cols;
  function day(i, t) { var j = i / 22 | 0, q = i % 22, r, on; if (j >= 46 || q > 19) { j = j % 46; q = q % 20; } r = j / cols | 0; on = t > 1.1 + j * .05; F.set(x0 + (j % cols) * g + (q % 5 + .5) * s, y0 + r * (4 * s + 8) + ((q / 5 | 0) + .5) * s, s, !on ? V2 : BAD.indexOf(j) >= 0 ? ((q % 5 === (q / 5 | 0)) || (q % 5 === 4 - (q / 5 | 0)) ? OR : O1) : q < 5 ? LIL : VIO); }
  function all(i, t) { if (i >= 1008) { F.set(F.W + 9, 9, 1, 0); return; } var r = i / 56 | 0, k = i % 56, ok = k < ORG[r][1], on = t > 2 + r * .12; F.set(mx + k * mp + mp / 2, my + r * rp + rp / 2, F.tall ? 3 : Math.min(mp - 1, rp - 4), ok && on ? (F.pick === r ? WHITE : r ? OR : PEACH) : F.pick === r ? V4 : V2); }
  return {
    end: 24, still: 18, reel: [{ t: 0, f: day, fly: 1.4 }, { t: 7.4, f: all, fly: 2, lag: 1 }],
    lay: function () {
      s = F.tall ? 4 : F.W >= 540 ? 8 : 6; cols = F.tall ? 8 : 12; g = Math.floor((F.W - 20) / cols); if (g > 5 * s + 5) g = 5 * s + (F.tall ? 8 : 5); x0 = Math.round((F.W - cols * g + (g - 5 * s)) / 2); y0 = F.tall ? 92 : 92;
      mp = F.tall ? Math.floor((F.W - 44) / 56) : Math.floor((F.W - 162) / 56); mx = F.tall ? 12 : 138; rp = F.tall ? 12 : Math.floor((F.H - 40) / 18); my = F.H - 6 - 18 * rp; if (F.tall) my = F.H - 8 - 18 * rp;
    },
    hit: function (x, y) { if (F.t < 8) return -1; var r = Math.floor((y - my) / rp); return r >= 0 && r < 18 && x > 0 ? r : -1; },
    over: function (t, b, u) {
      if (b.f === day) { var n = lim((t - 1.1) / 2.3, 0, 1); F.lines(wrap('один рабочий день: 46 проверок', Math.floor((F.W - 20) / 7)), F.cx, F.tall ? 10 : 18, PALE, { a: 'c', n: u * 40 }); F.text(Math.round(85 * n) + '% пройдено', F.cx, F.tall ? 34 : 42, WHITE, { a: 'c', k: 2 }); if (t > 4.4) F.text('день не засчитан', F.cx, F.H - (F.tall ? 26 : 34), OR, { a: 'c', k: 2, n: (t - 4.4) * 26 }); return; }
      F.text(F.tall ? '1 008 дней, чистых 190' : '1 008 рабочих дней, без ошибки прошли 190', F.tall ? 12 : mx, F.tall ? 14 : 8, PALE, { n: u * 40 });
      if (u > 1.5) ORG.forEach(function (m, r) { var y = my + r * rp + (rp - 12) / 2, hot = F.pick === r; if (!F.tall) F.text(m[0], mx - 8, y, hot || !r ? WHITE : VIO, { a: 'r' }); F.text(m[1], mx + 56 * mp + 5, y, hot || !r ? WHITE : m[1] ? LIL : V4); });
      if (!F.tall && u > 5) { F.text('лучшая модель', mx + 42 * mp, my + (rp - 12) / 2, PEACH, { bg: 0 }); F.text('типичная', mx + 9 * mp, my + 8.5 * rp + (rp - 12) / 2, PEACH, { bg: 0 }); }
      if (F.tall && u > 1.5) { F.text('лучшая модель: ' + ORG[0][1] + ' из 56', 12, 34, PEACH); F.text('типичная: 5–6 из 56', 12, 50, LIL); }
    }
  };
};
