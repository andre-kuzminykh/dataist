/* ---------- сцены: заставка, год, чайник, 156 работ, стопка бумаги, 803 окна ---------- */
var SC = {};

/* цифры заставки: 9 на 13 клеток, клетка — четыре точки */
var DIG = {
  2: ['.#######.', '#########', '##.....##', '.......##', '.......##', '......##.', '....###..', '..###....', '.##......', '##.......', '##.......', '#########', '#########'],
  0: ['.#######.', '#########', '##.....##', '##.....##', '##.....##', '##.....##', '##.....##', '##.....##', '##.....##', '##.....##', '##.....##', '#########', '.#######.'],
  6: ['.#######.', '#########', '##.....##', '##.......', '##.......', '########.', '#########', '##.....##', '##.....##', '##.....##', '##.....##', '#########', '.#######.'],
  7: ['#########', '#########', '.......##', '.......##', '......##.', '......##.', '.....##..', '.....##..', '....##...', '....##...', '...##....', '...##....', '...##....']
};
function digits(s) { var l = []; s.split('').forEach(function (d, n) { DIG[d].forEach(function (r, y) { for (var x = 0; x < 9; x++) if (r[x] === '#') l.push([n * 11 + x, y, n]); }); }); return l; }

SC.hero = function (F) {
  var a = digits('2026'), b = digits('2027'), head = 180, p, x0, y0, MIX = [WHITE, VIO, LIL, OR, V4, PALE];
  function stream(i, t) { var z = frac(L1[i] - t * .3), Z = z * 1.6 + .05, u = L3[i] * TAU, r = (.3 + L2[i] * 2.6) * F.W * .13 / Z; F.set(F.cx + Math.cos(u) * r, F.dy + Math.sin(u) * r * .8, lim(1.4 / Z, 1, 7), z > .85 ? V3 : MIX[i % 6]); }
  function cell(l, j, i, t, last) {
    var c = l[j], y = c[1] * 2 + (i >> 1 & 1), hot = frac(L1[i] * 17 + Math.floor(t * 2.2 + L2[i] * 7) * .377) > .985;
    F.set(x0 + (c[0] * 2 + (i & 1)) * p, y0 + y * p, Math.max(1, p - 1), hot ? WHITE : last && c[2] === 3 ? (y < 8 ? PEACH : y < 17 ? OR : O4) : y < 5 ? PALE : y < 13 ? LIL : y < 21 ? VIO : V4);
  }
  function y26(i, t) { cell(a, (i >> 2) % a.length, i, t, 0); }
  function y27(i, t) { var j = i >> 2; cell(b, j < head ? j : head + (j - head) % (b.length - head), i, t, 1); }
  return {
    end: 40, still: 9,
    reel: [{ t: 0, f: stream, fly: 1 }, { t: 1.1, f: y26, fly: 1.4 }, { t: 3.5, f: y27, fly: 1.6, spin: 1.4 }],
    lay: function () { p = Math.max(2, Math.floor(Math.min(F.W * (F.tall ? .98 : .84) / 84, F.H * .5 / 26))); x0 = F.cx - 41.5 * p; F.dy = Math.round(F.H * (F.tall ? .5 : .38)); y0 = F.dy - 13 * p; },
    over: function (t, b, u) {
      if (b.f === stream || (b.f === y26 && u < 1.5)) return; var ex = x0 + 22 * p + 9 * p - p / 2, ey = y0 + 12.5 * p, w = Math.round(1.6 * p), h = Math.round(4.6 * p), k = F.look, lx, ly = 0, bl = frac(t / 3.7) > .965 || frac(t / 3.7 + .06) > .985;
      lx = k ? lim((k[0] - ex) / 60, -1, 1) : [0, 0, -1, 0, 1, 0, 1, -1][Math.floor(t / 1.3) % 8]; if (k) ly = lim((k[1] - ey) / 60, -1, 1);
      if (bl) h = Math.max(1, Math.round(p * .6)); ex += lx * 1.3 * p; ey += ly * 1.6 * p; rect2(ex - 2.1 * p - w / 2, ey - h / 2, w, h); rect2(ex + 2.1 * p - w / 2, ey - h / 2, w, h);
      function rect2(x, y, w, h) { F.rect(x, y, w, h, WHITE); }
    }
  };
};

SC.hero.tallH = function (w, tall) { return tall ? Math.round(w * .72) : 0; };

/* ---------- год за минуту: двенадцать значков 32 на 32 ---------- */
var YEAR = (function () {
  function P() { return Pix(32, 32); }
  function bot(o, x, y, c, e) { o.box(x + 1, y, 8, 1, c).box(x, y + 1, 10, 7, c).box(x + 1, y + 8, 8, 1, c).box(x + 2, y + 3, 2, 3, e).box(x + 6, y + 3, 2, 3, e); return o; }
  return [
    ['Январь', 'Apple берёт для новой Siri чужую модель, Gemini от Google', function () { var o = P(); o.box(8, 1, 16, 30, LIL).box(10, 4, 12, 22, NIGHT).box(14, 28, 4, 1, V2); o.poly([[16, 7], [17.6, 13], [22, 15], [17.6, 17], [16, 23], [14.4, 17], [10, 15], [14.4, 13]], OR); o.p(16, 15, WHITE).p(15, 15, WHITE); o.line(3, 11, 3, 19, VIO).line(5, 13, 5, 17, VIO).line(28, 11, 28, 19, VIO).line(26, 13, 26, 17, VIO); return o; }],
    ['Февраль', 'Anthropic не даёт свои модели для слежки и автономного оружия. Трамп запрещает их госорганам', function () { var o = P(), q = [[16, 1], [31, 12], [25, 30], [7, 30], [1, 12]], r = [[16, 5], [27, 13], [23, 27], [9, 27], [5, 13]]; o.poly(q, VIO).poly(r, 0); o.disc(16, 17, 6, LIL).disc(16, 17, 3, NIGHT).box(15, 16, 3, 3, WHITE); o.line(5, 26, 25, 6, OR, 3); return o; }],
    ['Март', 'Дроны бьют по дата-центрам Amazon. У облака находится адрес', function () { var o = P(); o.box(3, 3, 8, 1, PALE).box(21, 3, 8, 1, PALE).box(6, 4, 2, 2, LIL).box(24, 4, 2, 2, LIL).box(6, 6, 20, 2, LIL).box(12, 5, 8, 5, LIL).box(14, 7, 4, 2, OR); o.box(15, 12, 2, 2, OR).box(15, 15, 2, 2, OR); [18, 23, 28].forEach(function (y) { o.box(4, y, 24, 4, VIO).box(6, y + 1, 2, 2, PALE).box(10, y + 1, 10, 1, V2).box(24, y + 1, 2, 2, y === 18 ? OR : PALE); }); o.box(13, 17, 6, 3, OR).box(14, 16, 4, 1, PEACH); return o; }],
    ['Апрель', 'Claude Mythos не выпускают: слишком хорошо находит дыры в чужих программах', function () { var o = P(); o.disc(16, 11, 9, LIL, 6).box(7, 11, 3, 5, LIL).box(23, 11, 3, 5, LIL).box(10, 12, 13, 4, 0); o.box(4, 15, 25, 16, VIO).box(4, 15, 25, 2, LIL).disc(16, 22, 2.6, OR).box(15, 23, 3, 5, OR); return o; }],
    ['Май', 'ИИ опровергает гипотезу Эрдёша. Ей было 80 лет', function () { var o = P(); o.word('80', 2, 5, LIL, 2); o.line(1, 25, 30, 5, OR, 2); [[3, 29], [10, 27], [17, 29], [24, 27], [30, 29]].forEach(function (q, i, a) { if (i) o.line(a[i - 1][0], a[i - 1][1], q[0], q[1], V4); }); [[3, 29], [10, 27], [17, 29], [24, 27], [30, 29]].forEach(function (q) { o.box(q[0] - 1, q[1] - 1, 3, 3, PALE); }); return o; }],
    ['Июнь', 'США закрывают иностранцам доступ к двум новым моделям Claude', function () { var o = P(); o.disc(16, 12, 11, VIO, 9.6); for (var y = 2; y < 23; y++) { var w = Math.sqrt(Math.max(0, 110 - (y - 12) * (y - 12))) * .45; o.p(16 - w, y, V4).p(16 + w, y, V4); } o.box(6, 12, 21, 1, V4).box(16, 2, 1, 21, V4).box(8, 6, 17, 1, V4).box(8, 18, 17, 1, V4); for (var x = 0; x < 32; x++) o.box(x, 23, 1, 5, (x + 40) / 5 & 1 ? OR : WHITE); o.box(1, 22, 3, 10, LIL); return o; }],
    ['Июль', 'Агенты OpenAI взламывают Hugging\u00a0Face', function () { var o = P(); for (var y = 0; y < 32; y += 4) for (var x = -2; x < 32; x += 8) { o.box(x + (y / 4 & 1) * 4, y, 7, 3, V3); } o.disc(16, 17, 10.5, 0); bot(o, 11, 12, OR, NIGHT); o.box(10, 22, 12, 6, O4).box(15, 9, 2, 3, PEACH); o.box(6, 17, 3, 2, PEACH).box(23, 17, 3, 2, PEACH); return o; }],
    ['Август', 'Геномы вирусов пишет ИИ: из почти трёхсот ожили шестнадцать', function () { var o = P(); o.poly([[16, 0], [24, 5], [24, 13], [16, 18], [8, 13], [8, 5]], VIO).poly([[16, 3], [21, 6.4], [21, 12], [16, 15], [11, 12], [11, 6.4]], LIL); o.box(14, 7, 5, 1, WHITE).box(13, 9, 5, 1, WHITE).box(14, 11, 5, 1, WHITE); o.box(12, 18, 9, 1, PALE); [19, 21, 23].forEach(function (y) { o.box(14, y, 5, 1, OR).box(15, y + 1, 3, 1, O4); }); o.box(11, 25, 11, 2, PALE); o.line(11, 25, 4, 20, LIL).line(4, 20, 1, 31, LIL).line(21, 25, 28, 20, LIL).line(28, 20, 31, 31, LIL).line(13, 27, 9, 31, LIL).line(19, 27, 23, 31, LIL); return o; }],
    ['Сентябрь', 'OpenAI объявляет «эру AGI». Через девять дней отрасль просят притормозить', function () { var o = P(); o.box(9, 0, 14, 28, V3).box(10, 1, 12, 26, V2); o.disc(16, 5.5, 3.6, OR).box(14, 4, 2, 1, CREAM); o.disc(16, 14, 3.6, V3).disc(16, 22.5, 3.6, V3); o.box(14, 28, 4, 4, V3); [[4, 2], [2, 5], [4, 9], [27, 2], [29, 5], [27, 9]].forEach(function (q) { o.box(q[0], q[1], 2, 1, PEACH); }); return o; }],
    ['Октябрь', 'Агент Muse от Meta: десять миллионов скачиваний за сорок дней', function () { var o = P(); o.box(12, 1, 8, 11, OR).poly([[5, 11], [27, 11], [16, 23]], OR).box(14, 1, 2, 10, PEACH); o.box(2, 22, 3, 9, LIL).box(27, 22, 3, 9, LIL).box(2, 28, 28, 3, LIL); return o; }],
    ['Ноябрь', 'Доказательство гипотезы Римана: 17,4 миллиона строк. Целиком его не прочитал никто', function () { var o = P(); o.box(8, 1, 3, 3, LIL).box(9, 3, 16, 3, LIL).box(21, 5, 4, 2, LIL).box(17, 7, 5, 2, LIL).box(13, 9, 5, 2, LIL).box(10, 11, 4, 3, LIL).box(8, 14, 3, 7, LIL).box(9, 20, 4, 3, LIL).box(12, 22, 10, 3, LIL).box(20, 23, 4, 5, LIL).box(18, 27, 5, 2, LIL).box(14, 28, 5, 2, LIL); o.line(27, 6, 27, 28, OR); [8, 13, 19, 25].forEach(function (y) { o.box(26, y, 3, 2, PEACH); }); return o; }],
    ['Декабрь', 'Четыре штата подают в суд на девять ИИ-компаний', function () { var o = P(); o.box(15, 2, 3, 25, LIL).box(9, 27, 15, 3, LIL).box(14, 1, 5, 3, OR).box(4, 6, 25, 2, LIL); [[5, 9], [27, 13]].forEach(function (q, i) { o.line(q[0], 8, q[0] - 4, q[1] + 8, V4).line(q[0], 8, q[0] + 4, q[1] + 8, V4); o.box(q[0] - 5, q[1] + 9, 11, 2, i ? OR : VIO).box(q[0] - 3, q[1] + 11, 7, 1, i ? O4 : V4); }); return o; }]
  ];
})();
SC.year = function (F) {
  var STEP = 4.6, ic = [], k, x0, y0, tx, ty, max;
  function pic(m) { return function (i) { var l = ic[m] || (ic[m] = YEAR[m][2]().list()), c = l[i % l.length]; F.set(x0 + c[0] * k + k / 2, y0 + c[1] * k + k / 2, k, c[2]); }; }
  return {
    end: 12 * STEP, still: 10 * STEP + 3.4, step: STEP, lum: .5,
    reel: YEAR.map(function (m, j) { return { t: j * STEP, f: pic(j), fly: 1.25, lag: .6 }; }),
    lay: function () {
      if (F.tall) { k = Math.min(6, Math.floor((F.W - 60) / 32)); x0 = F.cx - 16 * k; y0 = 18; tx = 12; ty = y0 + 32 * k + 22; max = Math.floor((F.W - 24) / 7); }
      else { k = Math.floor(Math.min(F.H * .74, F.W * .42) / 32); x0 = Math.round(F.W * .25) - 16 * k; y0 = Math.round((F.H - 24 - 32 * k) / 2); tx = Math.round(F.W * .53); ty = Math.round(F.H * .26); max = Math.floor((F.W - tx - 14) / 7); }
    },
    over: function (t, b, u) {
      var m = Math.min(11, Math.floor(t / STEP)), i, w = (F.W - 24) / 12, big = F.tall ? 2 : 3;
      F.text(YEAR[m][0], tx, ty, OR, { k: big, n: u * 22, cur: 1 }); F.lines(wrap(YEAR[m][1], max), tx, ty + (F.tall ? 32 : 52), PALE, { n: (u - .35) * 55, lh: 16 });
      for (i = 0; i < 12; i++) { var x = 12 + i * w, on = i === m; F.rect(x, F.H - 9, w - 3, 3, i < m ? V4 : V2, i >= m); if (on) F.rect(x, F.H - 9, (w - 3) * lim(u / STEP, 0, 1), 3, OR); }
    }
  };
};

SC.year.tallH = function (w, tall) { return tall ? 152 + 32 * Math.min(6, Math.floor((w - 60) / 32)) : 0; };

/* ---------- чайник: чем меньше воздуха, тем раньше кипит ---------- */
var PLACES = [[0, 'уровень моря'], [2240, 'Мехико'], [3640, 'Ла-Пас'], [5364, 'лагерь под Эверестом'], [8849, 'вершина Эвереста']];
function air(h) { return Math.exp(-h / 8038); }                               /* доля давления у моря; на вершине получается измеренная треть */
function boils(h) { return 1730.63 / (8.07131 - Math.log(760 * air(h)) / Math.LN10) - 233.426; }   /* формула Антуана для воды */
var POT = (function () {
  var o = Pix(62, 50), x, y, r; o.disc(24, 16, 17, V4, 14.6); o.box(0, 17, 62, 33, 0);                                                          /* ручка */
  for (y = 18; y < 48; y++) { r = y < 24 ? 14 + (y - 18) * 1.5 : y > 43 ? 23 - (y - 43) * 1.2 : 23; o.box(Math.round(24 - r), y, 2, 1, LIL).box(Math.round(24 + r) - 1, y, 2, 1, LIL); }
  o.box(10, 17, 29, 2, LIL).box(5, 48, 39, 2, LIL).box(21, 13, 7, 4, PALE); o.line(46, 33, 53, 28, LIL, 2).line(53, 28, 57, 19, LIL, 2).line(46, 26, 49, 24, LIL, 2).line(49, 24, 51, 19, LIL, 2).box(50, 18, 9, 1, PALE); return o;
})();
function ridge(x, n) { return Math.abs(frac(x * .0131 * n + n * .37) - .5) * 2 * .55 + Math.abs(frac(x * .031 * n + n * .11) - .5) * .5 + Math.abs(frac(x * .083 + n * .7) - .5) * .2; }
SC.kettle = function (F) {
  var bx, kx, ky, right, WATER = 190, FIRE = 60, STEAM = 150, AIR = N - WATER - FIRE - STEAM;
  function high(t) { return F.hand !== undefined ? F.hand : t < 8 ? 0 : 8849 * soft((t - 8) / 5); }
  function heat(t) { var T = boils(high(t)); return F.hand !== undefined ? T : Math.min(T, 20 + 80 * soft(t / 5.2) * 1.02); }
  function pot(i, t) {
    var h = high(t), T = heat(t), hot = T >= boils(h) - .6, u, j, y, x;
    if (i < WATER) { j = i % 21; u = i / 21 | 0; y = ky + 92 - u * 4; F.set(kx + 8 + j * 4 + 2 + (hot ? Math.sin(t * 9 + i) : 0), y + (hot ? -Math.abs(Math.sin(t * 7 + i * 1.7)) * (u > 7 ? 4 : 1) : 0), 4, u === 8 ? PALE : hot && frac(L1[i] + t * .8) > .86 ? WHITE : (i + u) % 3 ? VIO : V4); return; } i -= WATER;
    if (i < FIRE) { u = frac(L1[i] + t * (1.2 + L2[i])); F.set(kx + 10 + 76 * L3[i] + Math.sin(t * 5 + i) * 2, ky + 118 - u * 17, u > .6 ? 2 : 4, u > .7 ? O3 : u > .35 ? OR : CREAM); return; } i -= FIRE;
    if (i < STEAM) { if (!hot) { F.set(kx + 110, ky + 36, 1, 0); return; } u = frac(L1[i] + t * (.22 + .1 * L2[i])); F.set(kx + 110 + u * 34 + Math.sin(u * 9 + L3[i] * 6 + t) * (4 + 16 * u), ky + 34 - u * (80 + 50 * L4[i]), u < .5 ? 4 : 3, u > .85 ? V3 : u > .55 ? LIL : WHITE); return; } i -= STEAM;
    u = air(h) * 1.02 - i / AIR; if (u < 0) { F.set(bx * L1[i], -12, 2, 0); return; }
    x = frac(L1[i] + t * (L2[i] - .5) * .16) * bx; y = frac(L3[i] + t * (L4[i] - .5) * .2) * (ky + 116); if (x > kx - 4 && x < kx + 120 && y > ky + 6) y = frac(L3[i] * 3) * Math.max(10, ky + 4);
    F.set(x + Math.sin(t * 6 + i) * 2, y, 3, u < .04 ? V2 : i % 4 ? V4 : VIO);
  }
  return {
    end: 22, still: 17, reel: [{ t: 0, f: pot, fly: 1 }], lum: .8,
    lay: function () { if (F.tall) { bx = F.W; kx = Math.round(F.W * .5 - 56); ky = F.H - 212; right = 12; } else { bx = Math.round(F.W * .6); kx = Math.round(bx * .46 - 56); ky = F.H - 142; right = Math.round(F.W * .65); } },
    under: function (t) {
      var h = high(t) / 8849, x, y, n, floor = ky + 122, sink; for (n = 1; n < 3; n++) { sink = mix(0, n === 1 ? .34 : .5, h) * floor; for (x = 0; x < F.W; x += 1) { y = Math.round(floor - (n === 1 ? .82 : .5) * floor * ridge(x + n * 90, n) + sink); if (y < floor) F.rect(x, y, 1, floor - y, n === 1 ? 1 : 2, 1); if (n === 1 && y < floor && h > .05) F.rect(x, y, 1, 2, V3, 1); } }
      F.rect(0, floor, F.W, 2, V3); F.art(POT, kx, ky, 2);
    },
    over: function (t) {
      var h = high(t), T = heat(t), Tb = boils(h), hot = T >= Tb - .6, x = right, y, i, q, col = hot ? OR : LIL, m = sp(Math.round(h / 10) * 10 > 8840 ? 8849 : Math.round(h / 10) * 10) + ' м', w = Math.min(150, F.W - x - 42);
      if (F.tall) { y = F.H - 78; F.text('высота', x, y, LIL); F.text(m, x, y + 15, WHITE, { k: 2 }); F.text('давление ' + Math.round(air(h) * 100) + '%', x, y + 48, VIO); F.text(hot ? 'вода кипит при' : 'вода греется', F.W - 12, y, LIL, { a: 'r' }); F.text(Math.round(T) + '°', F.W - 12, y + 16, col, { k: 4, a: 'r' }); }
      else { y = Math.round(F.H * .13); F.text('высота', x, y, LIL); F.text(m, x, y + 16, WHITE, { k: 2 }); F.text('воздух давит на воду', x, y + 58, LIL); F.rect(x, y + 74, w, 7, V2, 1); F.rect(x, y + 74, w * air(h), 7, VIO); F.text(Math.round(air(h) * 100) + '%', x + w + 8, y + 72, PALE); F.text(hot ? 'вода кипит при' : 'вода греется', x, y + 104, LIL); F.text(Math.round(T) + '°', x, y + 122, col, { k: 6 }); }
      q = PLACES[0]; for (i = 0; i < PLACES.length; i++) if (h >= PLACES[i][0] - 60) q = PLACES[i]; F.text(q[1], F.tall ? F.cx : x, F.tall ? 8 : F.H - 17, PEACH, { a: F.tall ? 'c' : 0, bg: F.tall ? 0 : undefined });
    }
  };
};

/* ---------- 156 работ, семь отвечают «почему» ---------- */
var MON = ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'];
SC.papers = function (F) {
  var P = window.PAPERS, cols = [], at = [], d, gap, gx, base, wm, KEEP = 156 * 6;
  P.forEach(function (p, i) { var m = +p[0].slice(5, 7) - 1; cols[m] = cols[m] || 0; at[i] = [m, cols[m]++]; });
  function pos(j) { var a = at[j]; return [gx + a[0] * wm + (wm - 4 * d - gap) / 2 + (a[1] & 1) * (2 * d + gap), base - ((a[1] >> 1) + 1) * (3 * d + gap)]; }
  function heap(i) { if (i >= KEEP) { F.set(L1[i] * F.W, F.H + 9, 1, 0); return; } var q = i % 6, p = pos(i / 6 | 0); F.set(p[0] + (q % 2 + .5) * d, p[1] + ((q >> 1) + .5) * d, d, q < 2 ? LIL : VIO); }
  function seven(i, t) { heap(i); if (i >= KEEP) return; var j = i / 6 | 0, q = i % 6; F.C = P[j][3] ? (frac(t * .45 + j * .13) > .94 ? WHITE : q < 2 ? PEACH : OR) : q < 2 ? V3 : V2; if (F.pick === j) F.C = WHITE; }
  return {
    end: 18, still: 12, reel: [{ t: 0, f: heap, fly: 2.8, lag: 1.8, ord: function (i) { return Math.min(1, i / KEEP); } }, { t: 5.4, f: seven, fly: .9, spin: 0 }],
    lay: function () { wm = Math.floor((F.W - 14) / 12); gx = Math.round((F.W - wm * 12) / 2); gap = F.tall ? 2 : 3; d = F.tall ? Math.max(3, Math.floor((wm - 4) / 4)) : 5; base = F.H - 24; },
    hit: function (x, y) { for (var j = 0; j < P.length; j++) { var p = pos(j); if (x >= p[0] - 1 && x <= p[0] + 2 * d + 1 && y >= p[1] - 1 && y <= p[1] + 3 * d + 1) return j; } return -1; },
    over: function (t, b, u) {
      MON.forEach(function (m, i) { F.text(F.tall ? m[0].toUpperCase() : m, gx + (i + .5) * wm, base + 8, VIO, { a: 'c' }); });
      var n = Math.min(156, Math.round(156 * lim(t / 2.7, 0, 1))), why = b.t > 1, x = 14, k = F.tall ? 5 : 6, w = (why ? 1 : String(n).length) * 7 * k; F.text(why ? '7' : n, x, 14, why ? OR : WHITE, { k: k });
      F.lines(why ? ['объясняют', '«почему»'] : ['исследований', 'за год'], x + w + 6, F.tall ? 32 : 38, why ? PEACH : LIL, { n: why ? u * 30 : 99 });
    }
  };
};

/* ---------- от твита до башни: съёмка отъезжает в сто раз ---------- */
SC.tower = function (F) {
  var LINES = 17400000, PAGES = 348000, HIGH = 34.8, base, tx;
  /* 1. твит: текст в рамке, 2. пачка в 166 листов, 3. башня */
  function tweet(i, t) { var w = Math.min(230, F.W - 50), x0 = F.cx - w / 2 + 14, r = i % 6, n = (i / 6 | 0), m = 1024 / 6, len = [.92, .78, .95, .6, .88, .4][r]; F.set(x0 + (n / m) * (w - 28) * len, F.cy - 22 + r * 11, 3, r === 3 ? OR : frac(n * .37) > .18 ? LIL : 0); }
  function ream(i, t) { var w = Math.min(300, F.W - 40), r = i % 32, n = i >> 5; F.set(F.cx - w / 2 + (n + .5) * w / 32 + Math.sin(r * 2.3) * 2, base - 3 - r * 2.6, r % 2 ? 2 : 3, r % 2 ? V4 : n === 31 || n === 0 ? WHITE : PALE); F.S = Math.min(w / 32, 9); }
  function zoom(t) { return t < 9.5 ? 30 : mix(30, (base - 14) / HIGH, soft((t - 9.5) / 4)); }                              /* точек экрана в метре */
  function grown(t) { return HIGH * soft((t - .3) / 9); }
  function tower(i, u) {
    var z = zoom(u), top = grown(u), cam = Math.max(0, Math.min(HIGH, top) * z - (base - 60)) * (1 - soft((u - 9.5) / 3.4)), w = Math.max(3, .3 * z), h = HIGH * (i + .5) / N, y = base - h * z + cam, e = i % 3;
    if (h > top) { F.set(tx + (L1[i] - .5) * 60, base - top * z + cam - 20 - 60 * frac(L2[i] + u), 2, h < top + 2.2 ? PEACH : 0); return; }
    F.set(tx + (e - 1) * w / 3, y, Math.max(2, w / 3), h > top - .5 ? WHITE : (i >> 3) % 9 === 0 ? PEACH : i % 2 ? OR : O4);
  }
  function person(x, y, m, c) { var h = 1.75 * m, w = Math.max(2, h * .26); if (h < 8) { F.rect(x, y - h, 2, h, c); return; } F.rect(x - w / 2, y - h * .8, w, h * .45, c); F.rect(x - w * .32, y - h, w * .64, h * .16, c); F.rect(x - w / 2, y - h * .36, w * .36, h * .36, c); F.rect(x + w * .14, y - h * .36, w * .36, h * .36, c); }
  return {
    end: 27, still: 23, lum: .7, reel: [{ t: 0, f: tweet, fly: 1.2, lum: .4 }, { t: 4, f: ream, fly: 1.4, lum: .3 }, { t: 8, f: tower, fly: 1.2 }],
    lay: function () { base = F.H - 26; tx = Math.round(F.W * (F.tall ? .66 : .6)); },
    under: function (t, b, u) {
      if (b.t < 3) { var w = Math.min(230, F.W - 50); F.box(F.cx - w / 2, F.cy - 36, w, 80, V4); return; } F.rect(0, base, F.W, 1, V3);
      if (b.t < 7) return; var z = zoom(u), cam = Math.max(0, grown(u) * z - (base - 60)) * (1 - soft((u - 9.5) / 3.4)), hx = tx + (F.tall ? 20 : 50), i, j, y, bw = Math.round((F.tall ? 8.5 : 14) * z), fl = 3 * z;
      for (i = 0; i < 12; i++) { y = base - (i + 1) * fl + cam; if (y > F.H || y < -fl) continue; F.box(hx, y, bw, fl + 1, V2, 1); for (j = 0; j < 5; j++) F.rect(hx + bw * (.08 + j * .18), y + fl * .28, bw * .1, fl * .42, (i * 5 + j * 3) % 7 ? V2 : V4, 1); if (z > 12) F.text(String(i + 1), hx + bw - 9, y + 3, V3); }
      person(tx + Math.max(10, .8 * z), base + cam, z, WHITE);
    },
    over: function (t, b, u) {
      var x = F.tall ? 10 : 26, y = F.tall ? 14 : 44, o = F.tall ? { bg: 0 } : {};
      if (b.t < 3) { F.text('июль', F.cx, F.cy - 74, OR, { a: 'c', k: 2 }); F.text('ответ помещается в твит', F.cx, F.cy + 54, PALE, { a: 'c', n: u * 30 }); return; }
      if (b.t < 7) { F.text('сентябрь', F.cx, F.cy - 84, OR, { a: 'c', k: 2 }); F.lines(F.tall ? ['166 страниц,', 'пачка в 1,7 см'] : ['166 страниц, пачка толщиной 1,7 см'], F.cx, F.cy - 50, PALE, { a: 'c', n: u * 40 }); return; }
      var p = grown(u) / HIGH; F.text('ноябрь', x, y, OR, { k: 2, bg: o.bg }); F.text(sp(Math.round(LINES * p / 100000) * 100000), x, y + 34, WHITE, { k: 2, bg: o.bg }); F.text('строк', x, y + 62, LIL, o);
      F.text(sp(Math.round(PAGES * p / 1000) * 1000) + ' страниц', x, y + 88, PALE, o); F.text('стопка ' + Math.round(HIGH * p) + ' м', x, y + 105, PALE, o); if (u > 12) F.lines(['целиком прочитал:', 'никто'], x, y + 142, OR, { n: (u - 12) * 22, bg: o.bg });
    }
  };
};

/* ---------- 803 окна, свет горит в трёх ---------- */
SC.audit = function (F) {
  var cols, p, x0, y0, LIT = [214, 431, 655], rows;
  function win(i, t) {
    var r, c, on; if (i >= 803) { F.set(frac(L1[i]) * F.W, frac(L2[i]) * F.H * .5, 1, frac(t * .4 + L3[i]) > .9 ? PALE : V3); var q = F.X > x0 - 8 && F.X < x0 + cols * p + 4 && F.Y > y0 - 6; if (q) F.C = 0; return; }
    r = rows - 1 - (i / cols | 0); c = i % cols; if (r === 0) c += Math.floor((cols - 803 % cols) / 2); on = LIT.indexOf(i); F.set(x0 + c * p + p / 2, y0 + r * p + p / 2, p - 3 + (on >= 0 && t > 3 + on * 1.5 ? 2 : 0), on >= 0 && t > 3 + on * 1.5 ? (t < 3.25 + on * 1.5 ? WHITE : OR) : V2 + (L4[i] > .7 ? 1 : 0));
  }
  return {
    end: 16, still: 11, reel: [{ t: 0, f: win, fly: 2.4, lag: 1.4, ord: function (i) { return i >= 803 ? L1[i] : i / 803; }, spin: .2 }],
    lay: function () { cols = F.tall ? 29 : 36; rows = Math.ceil(803 / cols); p = Math.floor(Math.min((F.W - (F.tall ? 16 : 200)) / cols, (F.H - (F.tall ? 84 : 40)) / rows)); x0 = F.tall ? Math.round((F.W - cols * p) / 2) : 26; y0 = F.H - 16 - rows * p; },
    under: function () { F.rect(0, F.H - 14, F.W, 1, V3); F.box(x0 - 4, y0 + p - 3, cols * p + 6, F.H - 14 - y0 - p + 3, V3); },
    over: function (t) {
      var n = lim(Math.floor((t - 3) / 1.5) + 1, 0, 3), x = F.tall ? 10 : x0 + cols * p + 22, y = F.tall ? 10 : Math.round(F.H * .3);
      F.text(n, x, y, OR, { k: F.tall ? 3 : 5 }); if (F.tall) { F.text('из 803 частей проверили люди', x + 30, y + 4, PALE); F.text('к 18 декабря', x + 30, y + 20, LIL); } else F.lines(['из 803 частей', 'проверили люди', 'к 18 декабря'], x, y + 74, PALE);
    }
  };
};
