
/* chart_core.js — the chart used by the EA report's chart analysis (mt5_ea/live/report_template.html) and the trade chart of the
 * app (trade_chart.html). 2026-11-30 (user): "TradingView-like: light, easy to move, my lines kept as data".
 *
 * ChartCore.create(canvas, host) -> chart.  host (all functions, called each time):
 *   key()        id of what is shown (the view and the undo history follow it), e.g. 'PEURUSD|M15'
 *   bars()       {T, O, H, L, C, dig} for the current timeframe (T = Japan-time minutes, ascending) or null
 *   tf()         current timeframe ('D1' | 'H4' | 'H1' | 'M15'); new objects get it (their colour)
 *   lines()      the objects (array, changed in place)
 *   hist()       an object the undo / redo stacks are kept on (e.g. the draft)
 *   vis(l)       is this object shown on this timeframe (optional)
 *   focus()      {a, b} times to centre on (a trade), or null = the latest bars
 *   levels()     [[price, colour, label], ...] the trade's levels (optional), drawn as tags on the price axis
 *   overlay(x, G) extra drawing after the objects (optional)
 *   softDelete(l) true = keep the object with l.del = time (EA lines, the report's pair lines), false = remove it
 *   changed()    an object was added / moved / deleted / noted (save it)
 *   picked(k)    the selected object changed (-1 = none): the page shows its note box
 *   empty()      text when there are no bars
 * Objects (the report's format, kept as is): {type, t1, p1, t2, p2, tf, at, at2, note, src, eid, kind, side, moved, op, op2, del, lock}
 *   type: h (horizontal ray) / t (trendline ray) / b (box) / pc (parallel channel, + d = price offset of the 2nd line) / fib /
 *         txt (text) / eb, es (buy / sell area: an ellipse in the box t1,p1 - t2,p2; old marks without t2 = a small circle) /
 *         x (exit line: where to take profit) / sl (stop line) / ea (an EA level, dashed)
 * Tools that are not kept: the measure (📏).
 */
(function () {
  const TFC = {D1: '#ef4444', H4: '#22c55e', H1: '#38bdf8', M15: '#f472b6'}, TFN = {D1: '日足', H4: 'H4', H1: 'H1', M15: 'M15'};
  const EAK = {gateway: ['出入口', ''], fortress: ['砦', ''], band: ['抵抗体', '#e5e7eb'], prot: ['押し安値・戻り高値', ''], tl: ['トレンドライン', ''], cl15: ['調整ライン', '']};
  // 2026-12-05 (user): the lines take the colour of their timeframe (D1 red, H4 green, H1 light blue, M15 pink); the MAs moved to other colours
  const MAS = [[20, '#fbbf24'], [75, '#a78bfa'], [200, '#94a3b8']];
  const FIB = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.272, 1.618];
  const TOOLS = [['pan', '✋', '動かす'], ['t', '／', 'トレンドライン'], ['h', '―', '水平線'], ['b', '▭', 'ボックス'], 
                 ['eb', '買', '買いエリア（四角）'], ['es', '売', '売りエリア（四角）'], ['pb', '▲', '買いの入り（ピンポイント）'], ['ps', '▼', '売りの入り（ピンポイント）'], ['tu', '⇡', '目線：買い（ここから買いで見る）'], ['td', '⇣', '目線：売り（ここから売りで見る）'], ['tn', '↔', '目線：様子見（買いでも売りでも見ていない）'], ['x', '⇢', '決済ライン（利確したい所）'], ['sl', '✕', '損切りライン'], ['m', '📏', '測る（保存しない）']];
  const XLEN = 150;                                                                           // review page: exit / stop lines are short (px)
  const NEED = {t: 2, b: 2, fib: 2, m: 2, pc: 3, eb: 2, es: 2};                              // points per tool (others: 1)
  const NAME = {h: '水平線', t: 'トレンドライン', b: 'ボックス', pc: '平行チャネル', fib: 'フィボナッチ', txt: 'テキスト', eb: '買いエリア', es: '売りエリア', pb: '買いの入り', ps: '売りの入り', tu: '目線：買い', td: '目線：売り', tn: '目線：様子見', x: '決済ライン', sl: '損切りライン'};
  const nowJ = () => { const d = new Date(Date.now() + 9 * 3600e3); return d.toISOString().slice(0, 16).replace('T', ' '); };
  const tstr = m => { if (m == null) return '—'; const d = new Date(m * 60000); return d.toISOString().slice(0, 16).replace('T', ' '); };
  const eaName = l => l.kind === 'prot' || l.kind === 'fortress' ? TFN[l.tf || 'H4'] + ' 砦' : l.kind === 'gateway' ? TFN[l.tf || 'H4'] + ' 出入口' : l.kind === 'tl' ? TFN[l.tf] + ' トレンドライン' : l.kind === 'cl15' ? 'M15 調整ライン' : (EAK[l.kind] || [''])[0];
  const bs = (a, v) => { let lo = 0, hi = a.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] < v) lo = m + 1; else hi = m; } return lo; };
  function sma(c, n) { const o = new Array(c.length).fill(null); let s = 0; for (let i = 0; i < c.length; i++) { s += c[i]; if (i >= n) s -= c[i - n]; if (i >= n - 1) o[i] = s / n; } return o; }
  const segDist = (q, ax, ay, bx, by) => { const L2 = (bx - ax) ** 2 + (by - ay) ** 2, u = L2 ? Math.max(0, Math.min(1, ((q.x - ax) * (bx - ax) + (q.y - ay) * (by - ay)) / L2)) : 0; return Math.hypot(q.x - ax - u * (bx - ax), q.y - ay - u * (by - ay)); };
  const css = `.cc-wrap{position:relative;display:flex;gap:6px;align-items:stretch}.cc-bar{display:flex;flex-direction:column;gap:3px;flex:0 0 auto}
.cc-bar button{width:38px;height:34px;border:1px solid #334155;border-radius:8px;background:#172033;color:#e2e8f0;font-size:15px;cursor:pointer;padding:0;touch-action:manipulation}
.cc-bar button.on{background:#0e7490;border-color:#22d3ee}.cc-bar button:disabled{opacity:.35}.cc-bar .sep{height:4px}
.cc-main{position:relative;flex:1;min-width:0}.cc-main canvas{display:block;width:100%;touch-action:none;border-radius:10px;background:#0b1220}
.cc-ohlc{position:absolute;left:6px;top:4px;font:11px ui-monospace,Menlo,monospace;color:#cbd5e1;background:#0b1220cc;border-radius:6px;padding:1px 6px;pointer-events:none;white-space:nowrap;max-width:calc(100% - 76px);overflow:hidden;text-overflow:ellipsis}
.cc-pop{display:flex;flex-wrap:nowrap;align-items:center;gap:4px;min-height:34px;margin:0 0 4px;padding:2px 4px;border:1px solid #334155;border-radius:10px;background:#0f172a;overflow-x:auto;scrollbar-width:none;white-space:nowrap}
.cc-pop::-webkit-scrollbar{display:none}.cc-pop .cc-pe{color:#64748b;font-size:12px;padding:0 6px}
.cc-pop button{flex:0 0 auto;border:0;border-radius:7px;background:#1e293b;color:#e2e8f0;font-size:13px;padding:5px 9px;cursor:pointer}.cc-pop button.del{color:#f87171}
.cc-qd{position:absolute;width:24px;height:24px;padding:0;border:1px solid #7f1d1d;border-radius:6px;background:#1f0f14ee;color:#f87171;font-size:13px;line-height:22px;cursor:pointer;z-index:3}
.cc-qd[hidden]{display:none}
.cc-hint{position:absolute;left:50%;bottom:26px;transform:translateX(-50%);background:#0e7490ee;color:#fff;font-size:12px;border-radius:8px;padding:4px 10px;pointer-events:none;display:none}
@media (max-width:700px){.cc-wrap{flex-direction:column-reverse}.cc-bar{flex-direction:row;overflow-x:auto;scrollbar-width:none}.cc-bar::-webkit-scrollbar{display:none}
.cc-bar button{flex:0 0 auto;width:40px;height:38px}.cc-pop button{padding:5px 7px}.cc-bar .sep{width:4px;height:auto}}`;

  function create(cv, host) {
    if (!document.getElementById('cc-css')) { const st = document.createElement('style'); st.id = 'cc-css'; st.textContent = css; document.head.appendChild(st); }
    const wrap = document.createElement('div'); wrap.className = 'cc-wrap'; cv.parentNode.insertBefore(wrap, cv);
    const bar = document.createElement('div'); bar.className = 'cc-bar'; const main = document.createElement('div'); main.className = 'cc-main';
    wrap.appendChild(bar); wrap.appendChild(main); main.appendChild(cv);
    const ohlc = document.createElement('div'); ohlc.className = 'cc-ohlc'; main.appendChild(ohlc);
    // 2026-12-19 (user): the selected object's buttons in one fixed row above the chart (not on the line: it was in the way when dragging)
    const pop = document.createElement('div'); pop.className = 'cc-pop'; wrap.parentNode.insertBefore(pop, wrap);
    const POP0 = '<span class="cc-pe">線を選ぶと、ここで 時間足の色・固定・複製・削除 ができます</span>'; pop.innerHTML = POP0;
    const qd = document.createElement('button'); qd.className = 'cc-qd'; qd.textContent = '🗑'; qd.title = '削除'; qd.hidden = true; main.appendChild(qd);
    qd.addEventListener('click', e => { e.stopPropagation(); const d = pop.querySelector('[data-p="del"]'); d && d.click(); });
    qd.addEventListener('pointerdown', e => e.stopPropagation());
    const hint = document.createElement('div'); hint.className = 'cc-hint'; main.appendChild(hint);
    const C = {mode: 'pan', pick: -1, pend: null, magnet: true, views: {}, ys: {}, cross: null, meas: null, G: null, raf: 0, height: null};
    const H = () => { const h = host.hist ? host.hist() : C; h.hist = h.hist || []; h.redo = h.redo || []; return h; };
    const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    // every object gets a stable id (EA lines: their eid), so its history can be followed (2026-11-30, the line log)
    const L = () => { const ls = host.lines() || []; for (const l of ls) if (!l.id) l.id = l.eid || newId(); return ls; };
    const RO = () => !!(host.readOnly && host.readOnly());
    const vis = l => !l.del && (!host.vis || host.vis(l));
    // ------------------------------------------------------------------ undo / redo
    function snap(tag) { const h = H(); if (tag && h.histTag === tag) return; h.histTag = tag || ''; h.hist.push(JSON.stringify(L())); if (h.hist.length > 80) h.hist.shift(); h.redo = []; }
    function restore(from, to) { const h = H(); if (!h[from].length) return; h[to].push(JSON.stringify(L())); const ls = L(), old = JSON.parse(h[from].pop()); ls.splice(0, ls.length, ...old);
      h.histTag = ''; C.pick = -1; C.pend = null; host.changed && host.changed(); host.picked && host.picked(-1); toolbar(); draw(); }
    const undo = () => restore('hist', 'redo'), redo = () => restore('redo', 'hist');
    // ------------------------------------------------------------------ toolbar
    function toolbar() {
      const h = H();
      bar.innerHTML = TOOLS.map(([m, ic, tt]) => `<button data-m="${m}" class="${C.mode === m ? 'on' : ''}" title="${tt}">${ic}</button>`).join('') +
        `<span class="sep"></span><button data-a="mag" class="${C.magnet ? 'on' : ''}" title="マグネット（高値・安値・始値・終値に吸い付く）">🧲</button>` +
        `<button data-a="undo" ${h.hist.length ? '' : 'disabled'} title="元に戻す (Ctrl+Z)">↶</button><button data-a="redo" ${h.redo.length ? '' : 'disabled'} title="やり直す (Ctrl+Y)">↷</button>` +
        `<button data-a="in" title="拡大">＋</button><button data-a="out" title="縮小">－</button><button data-a="home" title="最初の位置へ">⌂</button>`;
    }
    bar.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.m) { if (RO() && b.dataset.m !== 'pan' && b.dataset.m !== 'm') { say('過去の線を見ている間は引けません'); setTimeout(() => say(''), 1500); return; } setMode(C.mode === b.dataset.m ? 'pan' : b.dataset.m); return; }
      const a = b.dataset.a; if (a === 'mag') { C.magnet = !C.magnet; toolbar(); } else if (a === 'undo') undo(); else if (a === 'redo') redo();
      else if (a === 'in') zoom(0.7); else if (a === 'out') zoom(1.4); else if (a === 'home') home(); });
    function setMode(m) { C.mode = m; C.pend = null; C.meas = null; if (m !== 'pan') select(-1); toolbar(); say(m === 'pan' ? '' : (NAME[m] || (m === 'm' ? '測る' : '')) + '：' + (m === 'pc' ? '線の 2 点 → 幅の 1 点を押す' : m === 'eb' || m === 'es' ? 'エリアの対角の 2 点を押す' : NEED[m] === 2 ? '2 点を押す' : '置く所を押す')); draw(); }
    function say(t) { hint.textContent = t; hint.style.display = t ? 'block' : 'none'; }
    // ------------------------------------------------------------------ selection pop-up (delete / duplicate / lock)
    function select(k, at) {
      C.pick = k; C.pickAt = at || C.pickAt; host.picked && host.picked(k);
      const l = k >= 0 ? L()[k] : null;
      if (!l) { pop.innerHTML = POP0; return; }
      const tfs = l.src === 'ea' || ['eb', 'es', 'x', 'sl'].includes(l.type) ? '' : ['D1', 'H4', 'H1', 'M15'].map(k => `<button data-tf="${k}" title="${TFN[k]}の線にする（色）" style="color:${TFC[k]};${l.tf === k ? 'background:' + TFC[k] + '33;outline:1px solid ' + TFC[k] : ''}">● ${k === 'D1' ? '日' : k === 'M15' ? '15' : k.slice(1) + 'H'}</button>`).join('');
      if (l.type === 'eb' || l.type === 'es') { pop.innerHTML = '<button data-p="del" class="del" title="削除">🗑 削除</button>'; return; }
      pop.innerHTML = `<button data-p="del" class="del" title="削除">🗑</button><button data-p="lock">${l.lock ? '🔓' : '🔒'}</button>${l.src === 'ea' ? '' : '<button data-p="dup" title="複製">⧉</button>'}${tfs}`;
    }
    function placePop() {
      const l = C.pick >= 0 ? L()[C.pick] : null, G = C.G; if (!l || !G || RO()) { qd.hidden = true; return; }
      const R = G.W - G.padR; let ax, ay;
      if (l.type === 'eb' || l.type === 'es') { const e = ell(l); ax = e.cx + e.rx + 4; ay = e.cy - e.ry - 26; }
      else if (l.type === 'x' || l.type === 'sl') { ax = Math.min(R, G.tx(l.t1) + XLEN) + 4; ay = G.Y(l.p1) - 12; }
      else if (l.type === 'h' || l.type === 'ea') { ax = Math.max(0, Math.min(R - 30, (C.pickAt && C.pickAt.x) || G.tx(l.t1) || 0)) + 10; ay = G.Y(l.p1) - 30; }
      else if (l.t2 != null && l.p2 != null) { const [[x1, y1], [x2, y2]] = pts(l); ax = Math.max(x1, x2) + 6; ay = Math.min(y1, y2) - 28; }
      else { ax = G.tx(l.t1) + 8; ay = G.Y(l.p1) - 30; }
      ax = Math.max(2, Math.min(R - 26, ax)); ay = Math.max(2, Math.min(G.H - G.padB - 26, ay));
      if (!isFinite(ax) || !isFinite(ay)) { qd.hidden = true; return; } qd.style.left = ax + 'px'; qd.style.top = ay + 'px'; qd.hidden = false;
    }
    pop.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const ls = L(), l = ls[C.pick]; if (!l) return; snap();
      if (b.dataset.tf) { l.tf = b.dataset.tf; l.at2 = nowJ(); select(C.pick); host.changed && host.changed(); toolbar(); draw(); return; }
      if (b.dataset.p === 'del') { if (host.softDelete && host.softDelete(l)) l.del = nowJ(); else ls.splice(C.pick, 1); select(-1); }
      else if (b.dataset.p === 'lock') { l.lock = l.lock ? 0 : 1; l.at2 = nowJ(); select(C.pick); }
      else if (b.dataset.p === 'dup') { const c = JSON.parse(JSON.stringify(l)); delete c.eid; delete c.src; delete c.del; c.at = nowJ(); delete c.at2; c.id = newId(); const dp = (C.G.hi - C.G.lo) * 0.04;
        ['p1', 'p2'].forEach(k => { if (c[k] != null) c[k] += dp; }); ls.push(c); select(ls.length - 1); }
      host.changed && host.changed(); toolbar(); draw(); });
    // ------------------------------------------------------------------ view
    function viewFor(B) {
      const key = host.key(), n = B.T.length; let v = C.views[key];
      if (!v) { const f = host.focus && host.focus(), want = Math.max(40, Math.round((C.G ? C.G.W : cv.clientWidth) / 6.5));
        if (f && f.exact && n > 2) { const T = B.T, dt = Math.min(T[n - 1] - T[n - 2], T[1] - T[0]) || 1, ix = t => t > T[n - 1] ? n - 1 + (t - T[n - 1]) / dt : t < T[0] ? (t - T[0]) / dt : bs(T, t);
          const ia = ix(f.a), ib = ix(f.b); v = {n: Math.max(15, Math.round(ib - ia)), i0: Math.round(ia)}; }
        else if (f && f.a != null) { const a = bs(B.T, f.a), b = f.b != null ? bs(B.T, f.b) : a, span = Math.max(b - a, 1), nn = Math.min(n, Math.max(want, span + 30)); v = {n: nn, i0: Math.max(0, a - Math.round((nn - span) * 0.55))}; }
        else v = {n: Math.min(n, want), i0: Math.max(0, n - want + Math.round(want * 0.12))};
        C.views[key] = v; }
      v.i0 = Math.max(-Math.round(v.n * 0.5), Math.min(n - 5, v.i0)); return v;
    }
    function zoom(k, cx) { const B = host.bars(); if (!B) return; const v = viewFor(B), c = cx != null ? v.i0 + cx : v.i0 + v.n / 2;
      v.n = Math.max(15, Math.min(3000, Math.round(v.n * k))); v.i0 = Math.round(c - (cx != null ? cx * k : v.n / 2)); draw(); }
    function home() { delete C.views[host.key()]; delete C.ys[host.key()]; draw(); }
    // ------------------------------------------------------------------ drawing
    function draw() { if (C.raf) return; C.raf = requestAnimationFrame(() => { C.raf = 0; paint(); }); }
    function paint() {
      const dpr = devicePixelRatio || 1, W = cv.clientWidth, Hh = C.height || (innerWidth <= 700 ? Math.max(300, Math.round(innerHeight * 0.58)) : Math.max(420, Math.min(720, Math.round(innerHeight * 0.7))));
      cv.style.height = Hh + 'px'; cv.width = W * dpr; cv.height = Hh * dpr; const x = cv.getContext('2d'); x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, W, Hh); C.G = null;
      const B = host.bars();
      if (!B || !B.T || !B.T.length) { x.fillStyle = '#94a3b8'; x.font = '13px sans-serif'; x.fillText((host.empty && host.empty()) || 'チャートデータがありません', 12, 28); ohlc.textContent = ''; return; }
      const {T, O, H: Hi, L: Lo, C: Cl} = B, dig = B.dig ?? 5, n = T.length, v = viewFor(B), padR = 64, padB = 22, bw = (W - padR) / v.n, i0 = v.i0;
      const a0 = Math.max(0, i0), a1 = Math.min(n, i0 + v.n);
      let lo = Infinity, hi = -Infinity; for (let i = a0; i < a1; i++) { if (Lo[i] < lo) lo = Lo[i]; if (Hi[i] > hi) hi = Hi[i]; }
      if (!isFinite(lo)) { lo = Lo[n - 1]; hi = Hi[n - 1]; }
      const lv = (host.levels && host.levels()) || []; lv.forEach(([p]) => { if (p && p > lo - (hi - lo) && p < hi + (hi - lo)) { lo = Math.min(lo, p); hi = Math.max(hi, p); } });
      const ys = C.ys[host.key()] || 1, mid = (lo + hi) / 2, half = ((hi - lo) / 2 || Math.abs(hi) * 0.001 || 1) * 1.08 * ys; lo = mid - half + (C.ys[host.key() + 'o'] || 0); hi = mid + half + (C.ys[host.key() + 'o'] || 0);
      const X = i => (i - i0 + 0.5) * bw, Y = p => 8 + (hi - p) / (hi - lo) * (Hh - padB - 8), dt = n > 1 ? T[n - 1] - T[n - 2] : 15;
      const tx = tm => { if (tm > T[n - 1]) return X(n - 1 + (tm - T[n - 1]) / dt); if (tm < T[0]) return X((tm - T[0]) / dt); const k = bs(T, tm); return X(k > 0 && T[k] > tm ? k - 1 + (tm - T[k - 1]) / Math.max(1, T[k] - T[k - 1]) : k); };
      const toI = xx => xx / bw - 0.5 + i0, toT = xx => { const k = Math.round(toI(xx)); return k < 0 ? T[0] + k * dt : k <= n - 1 ? T[k] : T[n - 1] + (k - (n - 1)) * dt; };
      const toP = yy => hi - (yy - 8) / (Hh - padB - 8) * (hi - lo);
      const G = C.G = {T, O, Hi, Lo, Cl, n, W, H: Hh, padR, padB, bw, i0, X, Y, tx, toT, toP, toI, lo, hi, dig, dt};
      x.font = '10px sans-serif';
      for (let k = 0; k <= 6; k++) { const p = lo + (hi - lo) * (k + 0.5) / 7; x.strokeStyle = '#141d30'; x.beginPath(); x.moveTo(0, Y(p)); x.lineTo(W - padR, Y(p)); x.stroke(); x.fillStyle = '#64748b'; x.fillText(p.toFixed(dig), W - padR + 5, Y(p) + 3); }
      const step = Math.max(1, Math.round(84 / bw)), tf = host.tf();
      for (let i = Math.ceil(Math.max(a0, 0) / step) * step; i < a1; i += step) { const xx = X(i) - 22; if (xx < 2 || xx > W - padR - 46) continue; x.fillStyle = '#64748b'; x.fillText(tf === 'D1' || tf === 'H4' ? tstr(T[i]).slice(2, 10) : tstr(T[i]).slice(5, 16), xx, Hh - 6); }
      const w = Math.max(1, bw * 0.68);
      for (let i = a0; i < a1; i++) { const up = Cl[i] >= O[i], y1 = Y(Math.max(O[i], Cl[i])), y2 = Y(Math.min(O[i], Cl[i]));
        x.strokeStyle = up ? '#e5e7eb' : '#64748b'; x.beginPath(); x.moveTo(X(i), Y(Hi[i])); x.lineTo(X(i), Y(Lo[i])); x.stroke();
        if (up) { x.fillStyle = '#0b1220'; x.fillRect(X(i) - w / 2, y1, w, Math.max(1, y2 - y1)); x.strokeRect(X(i) - w / 2, y1, w, Math.max(1, y2 - y1)); } else { x.fillStyle = '#64748b'; x.fillRect(X(i) - w / 2, y1, w, Math.max(1, y2 - y1)); } }
      if (!B.ma) B.ma = {20: sma(Cl, 20), 75: sma(Cl, 75), 200: sma(Cl, 200)};
      MAS.forEach(([p, col]) => { const m = B.ma[p]; x.strokeStyle = col; x.lineWidth = 1.2; x.beginPath(); let s0 = false;
        for (let i = a0; i < a1; i++) if (m[i] != null) { s0 ? x.lineTo(X(i), Y(m[i])) : x.moveTo(X(i), Y(m[i])); s0 = true; } x.stroke(); x.lineWidth = 1; });
      x.save(); x.beginPath(); x.rect(0, 0, W - padR, Hh - padB); x.clip();
      L().forEach((l, k) => { if (vis(l)) obj(x, l, k === C.pick); });
      if (C.pend) obj(x, C.pend, true, true);
      if (C.meas) meas(x);
      host.overlay && host.overlay(x, G);
      x.restore();
      lv.forEach(([p, col, lab]) => { const yy = Y(p); if (yy < 4 || yy > Hh - padB) return; x.fillStyle = col; x.fillRect(W - padR + 1, yy - 7, padR - 2, 14); x.fillStyle = '#0b1220'; x.font = 'bold 10px sans-serif'; x.fillText(lab, W - padR + 4, yy + 4); x.font = '10px sans-serif'; });
      if (C.cross) { const cx = C.cross.x, cy = C.cross.y; x.strokeStyle = '#94a3b888'; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(cx, 0); x.lineTo(cx, Hh - padB); x.moveTo(0, cy); x.lineTo(W - padR, cy); x.stroke(); x.setLineDash([]);
        x.fillStyle = '#334155'; x.fillRect(W - padR + 1, cy - 8, padR - 2, 16); x.fillStyle = '#fff'; x.fillText(toP(cy).toFixed(dig), W - padR + 4, cy + 4);
        const tt = tstr(toT(cx)).slice(0, tf === 'D1' ? 10 : 16), tw = tf === 'D1' ? 76 : 106; x.fillStyle = '#334155'; x.fillRect(cx - tw / 2, Hh - padB + 2, tw, 16); x.fillStyle = '#fff'; x.fillText(tt, cx - tw / 2 + 6, Hh - padB + 14); }
      const ci = C.cross ? Math.round(toI(C.cross.x)) : n - 1, j = Math.max(0, Math.min(n - 1, ci)), f = v => Number(v).toFixed(dig);
      const sw = (c, t) => `<span style="color:${c}">━</span>${t}`;
      ohlc.innerHTML = `${tstr(T[j]).slice(0, 16)}  始 ${f(O[j])}  高 ${f(Hi[j])}  安 ${f(Lo[j])}  終 ${f(Cl[j])}<div style="font-size:10px;opacity:.85">MA ${MAS.map(([p, c]) => sw(c, p)).join(' ')} ｜ 線 ${['D1', 'H4', 'H1', 'M15'].map(k => sw(TFC[k], TFN[k])).join(' ')}</div>`;
      placePop();
    }
    function col(l) { return l.type === 'ea' ? ((EAK[l.kind] || ['', ''])[1] || TFC[l.tf || 'H4'] || '#e2e8f0') : l.type === 'tn' ? '#a3a3a3' : l.type === 'eb' || l.type === 'pb' || l.type === 'tu' ? '#f43f5e' : l.type === 'es' || l.type === 'ps' || l.type === 'td' ? '#3b82f6' : l.type === 'x' ? '#fbbf24' : l.type === 'sl' ? '#f87171' : (TFC[l.tf] || '#e2e8f0'); }
    function pts(l) { const G = C.G; return [[G.tx(l.t1), G.Y(l.p1)], [G.tx(l.t2), G.Y(l.p2)]]; }
    function ray(ax, ay, bx, by) { const R = C.G.W - C.G.padR; if (Math.abs(bx - ax) < 0.5) return [bx, by]; const k = (by - ay) / (bx - ax); return bx >= ax ? [R, ay + k * (R - ax)] : [0, ay - k * ax]; }
    function obj(x, l, sel, pend) {
      const G = C.G, {Y, tx, W, padR, dig} = G, R = W - padR, c = col(l);
      x.strokeStyle = c; x.fillStyle = c; x.lineWidth = sel ? 2.2 : 1.5; x.setLineDash(l.type === 'ea' || l.src === 'ea' ? [7, 4] : l.type === 'x' || l.type === 'sl' ? [5, 3] : l.kind === 'band' ? [2, 3] : []);
      const lab = (t, xx, yy) => { x.setLineDash([]); x.font = '11px sans-serif'; x.fillText(t, xx, yy); x.font = '10px sans-serif'; };
      const two = l.t2 != null && l.p2 != null;
      if (l.type === 'h' || l.type === 'ea' || l.type === 'x' || l.type === 'sl') { const a = l.t1 != null ? Math.max(0, tx(l.t1)) : 0, e = l.type === 'x' || l.type === 'sl' ? Math.min(R, tx(l.t1) + XLEN) : R; if (a <= R && e > 0) { x.beginPath(); x.moveTo(a, Y(l.p1)); x.lineTo(e, Y(l.p1)); x.stroke();
        const nm = l.type === 'ea' ? eaName(l) + (l.moved ? '・動かした' : '') : l.type === 'x' ? '決済 ' + Number(l.p1).toFixed(dig) : l.type === 'sl' ? '損切り ' + Number(l.p1).toFixed(dig) : Number(l.p1).toFixed(dig);
        if (!(l.type === 'ea' && l.kind === 'band') || l.note) lab(nm + (l.note ? ' ' + l.note : ''), Math.min(R - 160, a + 4), Y(l.p1) - 4); } }
      else if (l.type === 't' && two) { let [[ax, ay], [bx, by]] = pts(l); const [ex, ey] = ray(ax, ay, bx, by); x.beginPath(); x.moveTo(ax, ay); x.lineTo(ex, ey); x.stroke(); if (l.note) lab(l.note, bx + 4, by - 6); }
      else if (l.type === 'b' && two) { const [[ax, ay], [bx, by]] = pts(l); x.globalAlpha = 0.13; x.fillRect(Math.min(ax, bx), Math.min(ay, by), Math.abs(bx - ax), Math.abs(by - ay)); x.globalAlpha = 1;
        x.strokeRect(Math.min(ax, bx), Math.min(ay, by), Math.abs(bx - ax), Math.abs(by - ay)); if (l.note) lab(l.note, Math.min(ax, bx) + 3, Math.min(ay, by) + 13); }
      else if (l.type === 'pc' && two) { const [[ax, ay], [bx, by]] = pts(l), d = l.d || 0, dy = Y(l.p1 + d) - Y(l.p1);
        x.globalAlpha = 0.1; x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, by); x.lineTo(bx, by + dy); x.lineTo(ax, ay + dy); x.closePath(); x.fill(); x.globalAlpha = 1;
        x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, by); x.moveTo(ax, ay + dy); x.lineTo(bx, by + dy); x.stroke();
        x.setLineDash([4, 4]); x.globalAlpha = 0.6; x.beginPath(); x.moveTo(ax, ay + dy / 2); x.lineTo(bx, by + dy / 2); x.stroke(); x.globalAlpha = 1; x.setLineDash([]); if (l.note) lab(l.note, bx + 4, by - 6); }
      else if (l.type === 'fib' && two) { const [[ax], [bx]] = pts(l), x0 = Math.min(ax, bx);
        FIB.forEach(f => { const p = l.p2 + (l.p1 - l.p2) * f, yy = Y(p); x.globalAlpha = f > 1 ? 0.45 : 0.9; x.beginPath(); x.moveTo(x0, yy); x.lineTo(R, yy); x.stroke();
          x.globalAlpha = 1; lab(`${f} (${p.toFixed(dig)})`, Math.max(2, x0 - 2) + 2, yy - 3); });
        x.globalAlpha = 0.5; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(ax, Y(l.p1)); x.lineTo(bx, Y(l.p2)); x.stroke(); x.setLineDash([]); x.globalAlpha = 1; }
      else if (l.type === 'txt') { const xx = tx(l.t1), yy = Y(l.p1); x.font = 'bold 13px sans-serif'; x.fillText(l.note || 'テキスト', xx, yy); x.font = '10px sans-serif'; if (sel) { x.strokeRect(xx - 3, yy - 15, Math.max(60, x.measureText(l.note || 'テキスト').width * 1.3) + 6, 20); } }
      else if (l.type === 'eb' || l.type === 'es') { const e = ell(l), up = l.type === 'eb'; x.setLineDash([]);       // 2026-12-19 (user): an area, not a point
        x.beginPath(); x.rect(e.cx - e.rx, e.cy - e.ry, 2 * e.rx, 2 * e.ry);  /* 2026-12-20 (user): a box, as it is judged */ x.globalAlpha = 0.18; x.fill(); x.globalAlpha = 1; x.stroke();
        lab((up ? '買い' : '売り') + (l.note ? ' ' + l.note : ''), e.cx - e.rx, up ? e.cy + e.ry + 13 : e.cy - e.ry - 4); }
      else if (l.type === 'tu' || l.type === 'td' || l.type === 'tn') { const xx = tx(l.t1); x.setLineDash([]); x.lineWidth = sel ? 3 : 2;   // 2026-12-22 (user): where they saw the H4 trend turn
        x.font = '11px sans-serif'; if (l.type === 'tn') x.setLineDash([6, 4]); x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, C.G.H - C.G.padB); x.stroke(); x.setLineDash([]); x.lineWidth = 1; x.fillText(l.type === 'tu' ? '目線：買い' : l.type === 'td' ? '目線：売り' : '目線：様子見', xx + 4, 42); x.font = '10px sans-serif'; }
      else if (l.type === 'pb' || l.type === 'ps') { const xx = tx(l.t1), yy = Y(l.p1), up = l.type === 'pb', d = up ? 1 : -1; x.setLineDash([]);   // 2026-12-21 (user): pinpoint entry
        x.beginPath(); x.moveTo(xx, yy + d * 2); x.lineTo(xx - 7, yy + d * 14); x.lineTo(xx + 7, yy + d * 14); x.closePath(); x.fill();
        if (sel) { x.strokeStyle = '#fff'; x.stroke(); } if (l.note) lab(l.note, xx + 9, yy + d * 14); }
      else if (pend) { x.beginPath(); x.arc(tx(l.t1), Y(l.p1), 4, 0, 7); x.fill(); }
      if (sel && !pend) handles(l).forEach(([hx, hy]) => { x.setLineDash([]); x.lineWidth = 1.5; x.fillStyle = '#0b1220'; x.strokeStyle = c; x.fillRect(hx - 6, hy - 6, 12, 12); x.strokeRect(hx - 6, hy - 6, 12, 12); });
      if (sel && l.lock) { x.fillStyle = c; x.fillText('🔒', tx(l.t1) + 4, Y(l.p1) + 14); }
      x.setLineDash([]); x.lineWidth = 1; x.globalAlpha = 1;
    }
    function ell(l) { const G = C.G; if (l.t2 == null || l.p2 == null) return {cx: G.tx(l.t1), cy: G.Y(l.p1), rx: 9, ry: 9};
      const [[ax, ay], [bx, by]] = pts(l); return {cx: (ax + bx) / 2, cy: (ay + by) / 2, rx: Math.max(3, Math.abs(bx - ax) / 2), ry: Math.max(3, Math.abs(by - ay) / 2)}; }
    function handles(l) { if (!['t', 'b', 'pc', 'fib', 'eb', 'es'].includes(l.type) || l.t2 == null) return []; const p = pts(l);
      if (l.type === 'pc') { const G = C.G, dy = G.Y(l.p1 + (l.d || 0)) - G.Y(l.p1); p.push([(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2 + dy]); } return p; }
    function meas(x) { const m = C.meas, G = C.G, ax = G.tx(m.t1), ay = G.Y(m.p1), bx = G.tx(m.t2), by = G.Y(m.p2), up = m.p2 >= m.p1;
      x.fillStyle = up ? '#22c55e22' : '#ef444422'; x.fillRect(Math.min(ax, bx), Math.min(ay, by), Math.abs(bx - ax), Math.abs(by - ay));
      const pip = G.dig === 3 || G.dig === 2 ? 0.01 : 0.0001, d = m.p2 - m.p1, bars = Math.round(Math.abs(G.toI(bx) - G.toI(ax)));
      const t = `${d >= 0 ? '+' : ''}${(d / pip).toFixed(1)} pips（${(d / m.p1 * 100).toFixed(2)}%）· ${bars} 本`;
      x.font = 'bold 12px sans-serif'; const w = x.measureText(t).width + 12, tx0 = Math.min(G.W - G.padR - w - 2, Math.max(2, bx - w / 2)), ty0 = up ? Math.min(ay, by) - 24 : Math.max(ay, by) + 6;
      x.fillStyle = up ? '#15803d' : '#b91c1c'; x.fillRect(tx0, ty0, w, 18); x.fillStyle = '#fff'; x.fillText(t, tx0 + 6, ty0 + 13); x.font = '10px sans-serif'; }
    // ------------------------------------------------------------------ hit tests
    function dist(l, q) {
      const G = C.G, {Y, tx} = G; if (!vis(l)) return Infinity;
      if (l.type === 'x' || l.type === 'sl') return q.x >= tx(l.t1) - 8 && q.x <= tx(l.t1) + XLEN + 8 ? Math.abs(Y(l.p1) - q.y) : Infinity;
      if (l.type === 'h' || l.type === 'ea') return q.x >= (l.t1 != null ? Math.max(0, tx(l.t1)) : 0) - 8 ? Math.abs(Y(l.p1) - q.y) : Infinity;
      if (l.type === 'eb' || l.type === 'es') { const e = ell(l), dx = Math.abs(q.x - e.cx) - e.rx, dy = Math.abs(q.y - e.cy) - e.ry;       // inside: picked
        return dx <= 0 && dy <= 0 ? Math.min(6, -Math.max(dx, dy)) : Math.hypot(Math.max(dx, 0), Math.max(dy, 0)); }
      if (l.type === 'tu' || l.type === 'td' || l.type === 'tn') return Math.abs(q.x - tx(l.t1)) - 2;
      if (l.type === 'pb' || l.type === 'ps') { const d = l.type === 'pb' ? 1 : -1; return Math.hypot(q.x - tx(l.t1), q.y - (Y(l.p1) + d * 9)) - 4; }
      if (l.type === 'txt') { const xx = tx(l.t1), yy = Y(l.p1); return q.x >= xx - 4 && q.x <= xx + 90 && q.y >= yy - 16 && q.y <= yy + 4 ? 2 : Infinity; }
      if (l.t2 == null) return Infinity;
      const [[ax, ay], [bx, by]] = pts(l);
      if (l.type === 'b') { const inX = q.x >= Math.min(ax, bx) - 6 && q.x <= Math.max(ax, bx) + 6, inY = q.y >= Math.min(ay, by) - 6 && q.y <= Math.max(ay, by) + 6;
        return inX && inY ? Math.min(Math.abs(q.x - ax), Math.abs(q.x - bx), Math.abs(q.y - ay), Math.abs(q.y - by), 6) : Infinity; }
      if (l.type === 'pc') { const dy = Y(l.p1 + (l.d || 0)) - Y(l.p1); return Math.min(segDist(q, ax, ay, bx, by), segDist(q, ax, ay + dy, bx, by + dy)); }
      if (l.type === 'fib') { if (q.x < Math.min(ax, bx) - 8) return Infinity; return Math.min(...FIB.map(f => Math.abs(Y(l.p2 + (l.p1 - l.p2) * f) - q.y))); }
      if (l.type === 't') { const [ex, ey] = ray(ax, ay, bx, by); return segDist(q, ax, ay, ex, ey); }
      return Infinity;
    }
    function hitObj(q) { let best = -1, bd = 14; L().forEach((l, k) => { const d = dist(l, q); if (d < bd) { bd = d; best = k; } }); return best; }
    function hitHandle(q) { const l = L()[C.pick]; if (!l || l.del || !C.G) return 0; const h = handles(l); for (let i = 0; i < h.length; i++) if (Math.hypot(q.x - h[i][0], q.y - h[i][1]) <= 16) return i + 1; return 0; }
    // magnet: the price of the nearest open / high / low / close of the bar under the pointer (within 16 px)
    function snapP(q) { const G = C.G, p = G.toP(q.y); if (!C.magnet) return p; const i = Math.round(G.toI(q.x)); if (i < 0 || i >= G.n) return p;
      let best = p, bd = 16; [G.O[i], G.Hi[i], G.Lo[i], G.Cl[i]].forEach(v => { const d = Math.abs(G.Y(v) - q.y); if (d < bd) { bd = d; best = v; } }); return best; }
    // ------------------------------------------------------------------ input
    let p = null, drag = null, moved = false, pinch = null, axis = null;
    const pos = e => { const r = cv.getBoundingClientRect(); return {x: e.clientX - r.left, y: e.clientY - r.top}; };
    cv.addEventListener('pointerdown', e => {
      if (pinch || !C.G) return; const q = pos(e); moved = false; drag = null; axis = null; cv.setPointerCapture(e.pointerId);
      const B = host.bars(), v = B ? viewFor(B) : null; p = {x: e.clientX, y: e.clientY, i0: v && v.i0, q, touch: e.pointerType !== 'mouse', o0: C.ys[host.key() + 'o'] || 0};
      if (q.x > C.G.W - C.G.padR) { axis = {y: e.clientY, ys: C.ys[host.key()] || 1}; return; }
      if (C.mode !== 'pan' || RO()) return;
      const hh = hitHandle(q); if (hh && !L()[C.pick].lock) { drag = {k: C.pick, h: hh, q, o: JSON.parse(JSON.stringify(L()[C.pick]))}; return; }
      const k = hitObj(q); if (k >= 0) drag = {k, q, o: JSON.parse(JSON.stringify(L()[k]))};
    });
    cv.addEventListener('pointermove', e => {
      const q = pos(e);
      if (!p) { if (e.pointerType === 'mouse' && C.G) { C.cross = q.x < C.G.W - C.G.padR ? q : null; if (C.pend && C.pend._live && (C.pend._n || 1) === 1) { C.pend.t2 = C.G.toT(q.x); C.pend.p2 = snapP(q); } draw(); } return; }
      if (pinch) return; if (Math.hypot(e.clientX - p.x, e.clientY - p.y) > 4) moved = true; if (!moved) return;
      if (axis) { C.ys[host.key()] = Math.max(0.1, Math.min(20, axis.ys * Math.exp((e.clientY - axis.y) / 150))); draw(); return; }
      const ls = L();
      if (drag && !ls[drag.k].lock) { const l = ls[drag.k], o = drag.o, G = C.G;
        if (!drag.snapped) { drag.snapped = 1; const h = H(); h.histTag = ''; h.hist.push(JSON.stringify(Object.assign([], ls, {[drag.k]: o}))); if (h.hist.length > 80) h.hist.shift(); h.redo = []; }
        if (l.src === 'ea' && !l.moved) { l.moved = 1; l.op = o.p1; if (o.p2 != null) l.op2 = o.p2; l.ot1 = o.t1; if (o.t2 != null) l.ot2 = o.t2; }
        if (drag.h === 3 && l.type === 'pc') l.d = G.toP(q.y) - (o.p1 + (o.p2 - o.p1) * 0.5);
        else if (drag.h) { l['t' + drag.h] = G.toT(q.x); l['p' + drag.h] = snapP(q); }
        else { const dp = G.toP(q.y) - G.toP(drag.q.y), dx = q.x - drag.q.x, sh = tm => G.toT(G.tx(tm) + dx);
          l.p1 = o.p1 + dp; if (o.p2 != null) l.p2 = o.p2 + dp; if (o.t1 != null) l.t1 = sh(o.t1); if (o.t2 != null) l.t2 = sh(o.t2); }
        l.at2 = nowJ(); C.pick = drag.k; C.pickAt = q; draw(); return; }
      if (C.mode === 'pan' || p.touch) { const B = host.bars(); if (!B) return; const v = viewFor(B); v.i0 = Math.round(p.i0 - (e.clientX - p.x) / C.G.bw);
        if (C.ys[host.key()]) C.ys[host.key() + 'o'] = p.o0 + (e.clientY - p.y) / (C.G.H - C.G.padB - 8) * (C.G.hi - C.G.lo);     // after a manual price scale: drag moves up / down too
        draw(); }
    });
    cv.addEventListener('pointerup', e => {
      const was = p, dr = drag; p = null; drag = null; if (!was || !C.G || pinch) return; const q = pos(e);
      if (axis) { if (!moved) { delete C.ys[host.key()]; delete C.ys[host.key() + 'o']; draw(); } axis = null; return; }
      if (C.mode === 'pan') {
        if (dr && dr.snapped) { host.changed && host.changed(); toolbar(); select(dr.k, q); draw(); return; }
        if (dr && !moved && !RO()) { select(dr.k, q); draw(); return; }
        if (!moved && host.tap && host.tap(C.G.T[Math.max(0, Math.min(C.G.n - 1, Math.round(C.G.toI(q.x))))], q)) { draw(); return; }
        if (!moved) { if (C.pick >= 0) select(-1); else if (was.touch) C.cross = C.cross ? null : q; draw(); }
        return;
      }
      if (moved && !C.pend) return;
      if (q.x > C.G.W - C.G.padR) return;
      const tm = C.G.toT(q.x), pr = snapP(q), need = NEED[C.mode] || 1;
      if (C.mode === 'm') { if (!C.pend) { C.pend = {type: 'm', t1: tm, p1: pr, t2: tm, p2: pr, _live: 1}; C.meas = null; say('もう 1 点を押す'); }
        else { C.meas = {t1: C.pend.t1, p1: C.pend.p1, t2: tm, p2: pr}; C.pend = null; say('測った（次を押すと消える）'); C.mode = 'pan'; toolbar(); setTimeout(() => say(''), 1500); }
        draw(); return; }
      if (!C.pend) { C.pend = {type: C.mode, t1: tm, p1: pr, tf: host.tf(), at: nowJ(), _n: 1, _live: 1}; if (need > 1) { C.pend.t2 = tm; C.pend.p2 = pr; say(need === 3 ? 'もう 1 点（線の 2 点目）' : 'もう 1 点'); draw(); return; } }
      else if (C.pend._n === 1) { C.pend.t2 = tm; C.pend.p2 = pr; C.pend._n = 2; if (need === 3) { C.pend.d = 0; say('幅の位置を押す'); draw(); return; } }
      else if (C.pend._n === 2 && C.pend.type === 'pc') { const k = (tm - C.pend.t1) / Math.max(1, C.pend.t2 - C.pend.t1); C.pend.d = pr - (C.pend.p1 + (C.pend.p2 - C.pend.p1) * k); }
      const l = C.pend; delete l._n; delete l._live; l.id = newId(); C.pend = null; snap(); L().push(l); host.changed && host.changed();
      C.mode = 'pan'; say(''); toolbar(); if (l.type === 'tu' || l.type === 'td' || l.type === 'tn') { select(-1); draw(); return; }   // turn marks: back to pan, nothing selected
      select(L().length - 1, q); draw();
    });
    cv.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !p) { C.cross = null; draw(); } });
    cv.addEventListener('wheel', e => { e.preventDefault(); if (!C.G) return; const q = pos(e); if (e.ctrlKey || Math.abs(e.deltaY) >= Math.abs(e.deltaX)) zoom(e.deltaY > 0 ? 1.12 : 0.89, C.G.toI(q.x) - C.G.i0);
      else { const B = host.bars(); if (B) { viewFor(B).i0 += Math.round(e.deltaX / C.G.bw); draw(); } } }, {passive: false});
    cv.addEventListener('dblclick', e => { const q = pos(e); if (C.G && q.x > C.G.W - C.G.padR) { delete C.ys[host.key()]; delete C.ys[host.key() + 'o']; draw(); } });
    cv.addEventListener('touchstart', e => { if (e.touches.length === 2) { pinch = {d: Math.abs(e.touches[0].clientX - e.touches[1].clientX)}; p = null; drag = null; } }, {passive: true});
    cv.addEventListener('touchmove', e => { if (pinch && e.touches.length === 2) { const d = Math.abs(e.touches[0].clientX - e.touches[1].clientX); if (Math.abs(d - pinch.d) > 14) { zoom(d > pinch.d ? 0.88 : 1.14); pinch.d = d; } } }, {passive: true});
    cv.addEventListener('touchend', e => { if (e.touches.length < 2) setTimeout(() => pinch = null, 60); });
    const onKey = e => {
      if (!document.body.contains(cv) || /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || '')) return;
      const k = e.key.toLowerCase();
      if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); }
      else if ((e.ctrlKey || e.metaKey) && k === 'y') { e.preventDefault(); redo(); }
      else if (e.altKey && {t: 't', h: 'h', f: 'fib', c: 'pc', b: 'b'}[k]) { e.preventDefault(); setMode({t: 't', h: 'h', f: 'fib', c: 'pc', b: 'b'}[k]); }
      else if ((k === 'delete' || k === 'backspace') && C.pick >= 0) { e.preventDefault(); pop.querySelector('[data-p=del]').click(); }
      else if (k === 'escape') { C.pend = null; C.meas = null; setMode('pan'); select(-1); draw(); }
    };
    addEventListener('keydown', onKey); addEventListener('resize', () => draw());
    toolbar();
    return {draw, undo, redo, zoom, home, setMode, select: k => { select(k); draw(); }, get pick() { return C.pick; }, get mode() { return C.mode; },
      resetView: () => { C.views = {}; draw(); },
      cross: () => C.cross, follow: (dn, n0) => { const v = C.views[host.key()]; if (v && v.i0 + v.n >= n0 - 3) v.i0 += dn; draw(); }, setHeight: h => { C.height = h; draw(); }, toolbar, G: () => C.G, eaName, NAME};
  }
  // the objects as they were at `at` ('yyyy-MM-dd HH:mm', Japan time) from the line log [{at, id, act, o}] and the current objects.
  // Objects with no log rows (made before the log existed / EA lines nobody touched): their current state when made by then.
  function asOf(log, cur, at) {
    const m = new Map(), logged = new Set();
    (log || []).forEach(e => { logged.add(e.id); if (String(e.at) <= at) { if (e.act === 'del') m.delete(e.id); else if (e.o) m.set(e.id, e.o); } });
    (cur || []).forEach(l => { const id = l.id || l.eid; if (!id || logged.has(id)) return;
      if (l.src === 'ea' && !l.moved) { if (!l.del || String(l.del) > at) m.set(id, Object.assign({}, l, {del: ''})); return; }
      if (l.at && String(l.at) > at) return; if (l.del && String(l.del) <= at) return; m.set(id, Object.assign({}, l, {del: ''})); });
    return [...m.values()].filter(l => l && !l.del).map(l => JSON.parse(JSON.stringify(l)));
  }
  window.ChartCore = {create, TFC, TFN, eaName, NAME, nowJ, tstr, asOf};
})();
