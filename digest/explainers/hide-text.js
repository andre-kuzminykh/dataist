// Мелкий текст сайта в ролике не читается: прячем его, а значки и короткие подписи оставляем.
//  * значки сайта — символы шрифта-иконок (Private Use Area, в том числе внутри SVG) — остаются всегда;
//  * rules: [{ sel, map? }] — текст внутри sel остаётся: с map он заменяется короткой подписью в одну строку
//    (нет в map — прячется), без map — остаётся как есть;
//  * крупная короткая надпись (от 24px, до 16 символов) остаётся сама;
//  * всё остальное прячется; текст, который сайт добавляет по ходу анимации, — тоже (MutationObserver).
// Подключается в record.js через context.addInitScript(hideText, { keep, rules, css }).
function hideText(opts) {
  const o = opts || {}, rules = o.rules || [], SVG = 'http://www.w3.org/2000/svg';
  const isIcon = t => { const s = t.replace(/\s+/g, ''); return !!s && [...s].every(c => { const p = c.codePointAt(0); return (p >= 0xE000 && p <= 0xF8FF) || p >= 0xF0000; }); };
  const start = () => {
    const css = document.createElement('style');
    css.textContent = '.vt-x{visibility:hidden!important;opacity:0!important}' +
      'input,textarea{color:transparent!important;caret-color:transparent!important}::placeholder{color:transparent!important}' + (o.css || '');
    document.head.appendChild(css);
    const rule = el => rules.find(r => el.closest(r.sel));
    const handle = t => {
      const p = t.parentElement, txt = t.nodeValue;
      if (!p || !txt.trim() || p.closest('script,style,noscript,.vt-x,[data-vt]') || isIcon(txt)) return;
      if (o.keep && p.closest(o.keep)) return;
      const r = rule(p);
      if (r && !r.map) return;
      if (r && r.map) { const k = Object.keys(r.map).find(k => txt.trim().toLowerCase().includes(k.toLowerCase()));
        if (k) { t.nodeValue = r.map[k]; p.setAttribute('data-vt', '1'); return; } }
      if (!r && !p.closest('svg')) { const fs = parseFloat(getComputedStyle(p).fontSize); if (fs >= 24 && txt.trim().length <= 16) return; }
      if (p.closest('svg')) { const s = document.createElementNS(SVG, 'tspan'); s.setAttribute('visibility', 'hidden'); s.setAttribute('class', 'vt-x');
        p.insertBefore(s, t); s.appendChild(t); }
      else { const s = document.createElement('span'); s.className = 'vt-x'; p.insertBefore(s, t); s.appendChild(t); }
    };
    const wrap = root => {
      if (root.nodeType === 3) { handle(root); return; }
      if (root.nodeType !== 1) return;
      const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), list = [];
      let n; while ((n = w.nextNode())) list.push(n);
      list.forEach(handle);
    };
    wrap(document.body);
    new MutationObserver(ms => ms.forEach(m => m.type === 'characterData' ? handle(m.target) : m.addedNodes.forEach(wrap)))
      .observe(document.body, { childList: true, subtree: true, characterData: true });
  };
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
}
module.exports = { hideText };
