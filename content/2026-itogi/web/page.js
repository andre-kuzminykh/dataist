/* ---------- страница: сцены включаются, когда до них долистали ---------- */
(function () {
  var doc = document, win = window, calm = win.matchMedia('(prefers-reduced-motion: reduce)'), all = [], by = {}, last = 0, wanted = 0;
  function el(s, r) { return (r || doc).querySelector(s); }
  function els(s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); }
  function num(x, d) { return x.toFixed(d || 0).replace('.', ','); }

  /* сколько точек влезает: точка всегда целое число пикселей экрана */
  function fit(o) {
    var r = win.devicePixelRatio || 1, w = o.tube.clientWidth, n = Math.max(1, Math.ceil(1.18 * r - .01)), W = Math.floor(w * r / n), H, tall, sc = SC[o.name];
    if (W >= 440) { while (w * r / (n + 1) >= 540) n++; W = Math.min(640, Math.floor(w * r / n)); H = Math.round(W * 9 / 16); tall = false; }
    else { tall = true; n = Math.max(1, Math.floor(w * r / 236)); while (n > 1 && n / r > 2) n--; W = Math.min(300, Math.floor(w * r / n)); H = Math.round(lim(W * 1.2, 290, 360)); }
    if (sc.tallH) H = sc.tallH(W, tall) || H;
    o.W = W; o.H = H; o.tall = tall; o.n = n; o.r = r; o.tube.style.setProperty('--h', H * n / r + 'px'); o.tube.style.setProperty('--ar', 'auto'); o.tube.style.setProperty('--dot', n / r + 'px'); o.tube.style.setProperty('--l', Math.max(0, Math.floor((w * r - W * n) / 2)) / r + 'px');
    if (o.film) apply(o);
  }
  function apply(o) {
    var F = o.film, k = o.n / o.r; F.size(o.W, o.H, o.tall); F.top.style.width = o.W * k + 'px'; F.top.style.height = o.H * k + 'px'; F.glow.style.width = F.glow.width * G * k + 'px'; F.glow.style.height = F.glow.height * G * k + 'px'; draw(o, 0);
  }
  function wake(o) { if (o.film) return; o.film = Film(o.tube, SC[o.name]); o.t = 0; if (o.set) o.set(o.film); if (calm.matches) { o.t = o.film.sc.still; o.film.fresh(); } apply(o); if (o.ready) o.ready(o); }
  function draw(o, dt) { o.film.frame(o.t, dt); if (o.tick) o.tick(o); }
  function loop(now) {
    wanted = 0; var dt = lim((now - last) / 1000, 0, .05), run = all.filter(function (o) { return o.film && o.seen && !o.stop; }); last = Math.max(last, now); if (run.length) again();
    run.forEach(function (o) { o.t += dt; if (o.t >= o.film.sc.end) o.t = o.from || 0; draw(o, dt); });
  }
  function again() { if (!wanted) { if (!last || performance.now() - last > 200) last = performance.now(); wanted = win.requestAnimationFrame(loop); } }
  function button(o) { if (!o.pp) return; o.pp.className = 'pp' + (o.stop ? ' go' : ''); o.pp.setAttribute('aria-label', o.stop ? 'Включить анимацию' : 'Остановить анимацию'); }
  function play(o, yes) { o.stop = !yes; button(o); if (yes) again(); }
  function jump(o, t) { wake(o); o.t = t; if (o.stop || !o.seen) draw(o, 0); }

  els('.tube').forEach(function (b) {
    var o = { tube: b, name: b.getAttribute('data-scene'), fig: b.parentNode, t: 0, seen: false, stop: calm.matches }; o.pp = el('.pp', o.fig); all.push(o); by[o.name] = o; fit(o); button(o);
    if (o.pp) o.pp.addEventListener('click', function () { var f = o.film; if (o.stop && f && f.hand !== undefined) f.hand = undefined; play(o, o.stop); });
  });

  function start() {
    if ('IntersectionObserver' in win) {
      var near = new IntersectionObserver(function (l) { l.forEach(function (e) { var o = all.filter(function (x) { return x.tube === e.target; })[0]; if (e.isIntersecting) { wake(o); near.unobserve(e.target); } }); }, { rootMargin: '60% 0px' });
      var here = new IntersectionObserver(function (l) { l.forEach(function (e) { var o = all.filter(function (x) { return x.tube === e.target; })[0], big = e.rootBounds ? e.intersectionRect.height / e.rootBounds.height : 0; o.seen = e.intersectionRatio > .3 || big > .4; if (o.seen) { wake(o); again(); } }); }, { threshold: [0, .15, .32, .5, .8] });
      all.forEach(function (o) { near.observe(o.tube); here.observe(o.tube); });
    } else all.forEach(function (o) { wake(o); o.seen = true; again(); });
  }
  if (doc.fonts && doc.fonts.load) Promise.race([Promise.all([doc.fonts.load('11px DM', 'A'), doc.fonts.load('11px DM', 'Я')]), new Promise(function (ok) { setTimeout(ok, 2500); })]).then(start, start); else start();
  var again2 = 0, was = win.innerWidth; win.addEventListener('resize', function () { if (win.innerWidth === was) return; was = win.innerWidth; clearTimeout(again2); again2 = setTimeout(function () { all.forEach(fit); }, 120); });
  function spot(o, e) { var b = o.film.top.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * o.W, (e.clientY - b.top) / b.height * o.H]; }

  /* глаза заставки следят за курсором */
  win.addEventListener('pointermove', function (e) { var o = by.hero; if (o && o.film && o.seen) o.film.look = spot(o, e); }, { passive: true });

  /* год: кнопки месяцев */
  (function () {
    var o = by.year, bs = o ? els('.chips button', o.fig) : [], cur = -1; if (!o) return;
    o.tick = function () { var m = Math.min(11, Math.floor(o.t / o.film.sc.step)); if (m === cur) return; cur = m; bs.forEach(function (b, i) { if (i === m) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }); };
    bs.forEach(function (b, i) { b.addEventListener('click', function () { jump(o, i * o.film.sc.step + (o.stop ? 3.4 : .01)); }); });
  })();

  /* чайник: высоту задаёт читатель */
  (function () {
    var o = by.kettle, r = o && el('input', o.fig), out = o && el('output', o.fig); if (!r) return;
    function show() { var h = +r.value, q = PLACES[0]; PLACES.forEach(function (p) { if (h >= p[0] - 60) q = p; }); out.textContent = sp(h) + ' м: вода кипит при ' + Math.round(boils(h)) + '°'; r.setAttribute('aria-valuetext', out.textContent); }
    r.addEventListener('input', function () { wake(o); o.film.hand = +r.value; if (o.t < 9) o.t = 9; show(); if (o.stop || !o.seen) draw(o, 0); }); show();
    o.tick = function () { if (o.film.hand === undefined && !o.stop) { var h = o.t < 8 ? 0 : 8849 * soft((o.t - 8) / 5); if (Math.abs(h - r.value) > 1) { r.value = h; show(); } } };
  })();

  /* 156 работ: название под листком */
  (function () {
    var o = by.papers, say = o && el('.say', o.fig), list = o && el('.long', o.fig), M = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split(' '), P = win.PAPERS; if (!o) return;
    function url(p) { return 'https://arxiv.org/abs/' + p[2]; }
    function day(p) { return +p[0].slice(8) + ' ' + M[+p[0].slice(5, 7) - 1]; }
    function pick(j, link) { if (!o.film || o.film.pick === j) return; o.film.pick = j; if (j >= 0) { say.textContent = day(P[j]) + ': '; if (P[j][2]) { var a = doc.createElement('a'); a.href = url(P[j]); a.target = '_blank'; a.rel = 'noopener'; a.textContent = P[j][1]; say.appendChild(a); } else say.appendChild(doc.createTextNode(P[j][1])); } if (o.stop) draw(o, 0); }
    o.tube.addEventListener('pointermove', function (e) { if (o.film && e.pointerType === 'mouse') { var p = spot(o, e), j = o.film.sc.hit(p[0], p[1]); if (j >= 0) pick(j); } });
    o.tube.addEventListener('click', function (e) { if (!o.film) return; var p = spot(o, e), j = o.film.sc.hit(p[0], p[1]); if (j < 0) j = near(p); if (j >= 0) pick(j); });
    function near(p) { for (var r = 3; r < 14; r += 3) for (var a = 0; a < 8; a++) { var j = o.film.sc.hit(p[0] + Math.cos(a * .785) * r, p[1] + Math.sin(a * .785) * r); if (j >= 0) return j; } return -1; }
    var box = list && list.parentNode; if (box) box.addEventListener('toggle', function () { if (!box.open || list.firstChild) return; P.forEach(function (p) { var li = doc.createElement('li'), a = doc.createElement('a'); li.textContent = p[0].slice(8) + '.' + p[0].slice(5, 7) + ' '; if (p[2]) { a.href = url(p); a.target = '_blank'; a.rel = 'noopener'; } a.textContent = p[1]; li.appendChild(a); list.appendChild(li); }); });
  })();

  /* часы: а если темп изменится */
  (function () {
    var o = by.hours, r = o && el('input', o.fig), out = o && el('output', o.fig), say = o && el('.say', o.fig), M = 'январе феврале марте апреле мае июне июле августе сентябре октябре ноябре декабре'.split(' '); if (!r) return;
    function show() { var T = +r.value, d = new Date(Date.UTC(2026, 8, 3) + Math.log(200 / 27.4) / Math.LN2 * T * 30.44 * 864e5), ok = d <= new Date(Date.UTC(2027, 11, 29)); out.textContent = num(T, 1) + ' мес.'; say.textContent = '200 часов будет в ' + M[d.getUTCMonth()] + ' ' + d.getUTCFullYear() + '-го, ' + (ok ? 'к сверке прогноз сбудется' : 'к сверке прогноз не сбудется'); r.setAttribute('aria-valuetext', out.textContent + ' ' + say.textContent); }
    r.addEventListener('input', function () { wake(o); o.film.tempo = +r.value; if (o.t < 16 || o.t > 20) o.t = 16.2; show(); if (o.stop || !o.seen) draw(o, 0); }); show();
  })();

  /* рабочие дни: строка модели */
  (function () {
    var o = by.days, say = o && el('.say', o.fig); if (!o) return;
    function row(e) { if (!o.film) return; var p = spot(o, e), j = o.film.sc.hit(p[0], p[1]); if (j < 0 || j === o.film.pick) return; o.film.pick = j; var m = ORG[j]; say.textContent = m[0] + ': без ошибки ' + m[1] + ' из 56 дней, проверок пройдено ' + num(m[2], 1) + '%, день стоит $' + num(m[3], 2); if (o.stop) draw(o, 0); }
    o.tube.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') row(e); }); o.tube.addEventListener('click', row);
  })();

  /* муха: выключаем нейроны */
  (function () {
    var o = by.fly, bs = o ? els('.btn', o.fig) : [], say = o && el('.say', o.fig); if (!o) return;
    bs.forEach(function (b, i) { b.addEventListener('click', function () { wake(o); var F = o.film; F.off = F.off || [0, 0, 0]; F.off[i] = F.off[i] ? 0 : 1; b.setAttribute('aria-pressed', F.off[i] ? 'true' : 'false'); if (o.t < 16) o.t = 16; F.stopped = o.t * .16; o.from = F.off[0] || F.off[1] || F.off[2] ? 16 : 0; say.textContent = o.from ? 'Ритма больше нет: в минимальной схеме нужны все три' : 'Все три на месте, муха снова идёт'; if (o.stop || !o.seen) draw(o, 0); }); });
  })();

  /* прогнозы читателя */
  (function () {
    var box = el('.mine'), key = 'dataist-2027', mine = {}, rs, area, note; if (!box) return; rs = els('input[type=range]', box); area = el('textarea', box); note = el('.say', box);
    try { mine = JSON.parse(localStorage.getItem(key) || '{}') || {}; } catch (e) { }
    function show(r) { var v = mine[r.id], out = r.parentNode.querySelector('output'); if (typeof v === 'number') { r.value = v; r.classList.add('set'); out.textContent = 'вы ' + v + '%'; r.setAttribute('aria-valuetext', v + '%'); } else { out.textContent = 'вы ?'; r.setAttribute('aria-valuetext', 'не выбрано'); } }
    rs.forEach(function (r) { show(r); function set() { mine[r.id] = +r.value; show(r); try { localStorage.setItem(key, JSON.stringify(mine)); } catch (e) { } } r.addEventListener('input', set); r.addEventListener('click', set); });
    function text() { var l = ['Мои прогнозы на 2027 год, сверяю 29 декабря 2027-го:']; rs.forEach(function (r) { var v = mine[r.id]; if (typeof v === 'number') l.push('• ' + el('label[for=' + r.id + ']', box).textContent + ': ' + v + '% (у автора ' + r.getAttribute('data-me') + '%)'); }); l.push('https://dataist.ai/thoughts/2027-chego-zhdat-ot-ii/'); return l; }
    el('.btn.big', box).addEventListener('click', function () {
      var l = text(); if (l.length < 3) { note.textContent = 'Сначала подвиньте хотя бы один ползунок'; return; } var s = l.join('\n');
      function hand() { area.hidden = false; area.value = s; area.focus(); area.select(); note.textContent = 'Скопируйте текст из рамки'; }
      try { navigator.clipboard.writeText(s).then(function () { note.textContent = 'Скопировано. Сохраните до 29 декабря 2027-го'; }, hand); } catch (e) { hand(); }
    });
  })();

  /* заголовок печатается, дорожка чтения, рельс глав, справки по ссылке */
  var h = el('.ty'); if (h && !calm.matches) { h.innerHTML = h.textContent.split('').map(function (c, i) { return '<i style="--i:' + i + '">' + (c === ' ' ? '&nbsp;' : c) + '</i>'; }).join(''); el('.cur').style.setProperty('--n', h.children.length); el('.cur').classList.add('go'); }
  var bar = el('.bar i'), tick = 0, hs = els('h2[id]'), rail = els('.rail a'); function read() { tick = 0; var d = doc.documentElement, end = el('.end').getBoundingClientRect().top + win.scrollY - win.innerHeight, i = -1; bar.style.setProperty('--r', lim(win.scrollY / Math.max(1, end), 0, 1) * 100 + '%'); hs.forEach(function (x, j) { if (x.getBoundingClientRect().top < win.innerHeight * .5) i = j; }); rail.forEach(function (a, j) { a.classList.toggle('on', j === i); }); }
  win.addEventListener('scroll', function () { if (!tick) tick = win.requestAnimationFrame(read); }, { passive: true }); read();
  function unfold() { var id = location.hash.slice(1), x; try { x = id && doc.getElementById(decodeURIComponent(id)); } catch (e) { } if (x && x.tagName === 'DETAILS') { x.open = true; x.scrollIntoView(); } }
  win.addEventListener('hashchange', unfold); els('a[href^="#"]').forEach(function (a) { a.addEventListener('click', function () { setTimeout(unfold, 0); }); }); unfold();
  win.FILMS = by;
})();
