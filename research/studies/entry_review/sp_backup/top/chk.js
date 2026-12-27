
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

;

const SHEET = '1wPbALJwAZs7gUGs7anNvTqql2udX8lsMP51zSsHSkAM', TAB = 'EA_EntryAreas';
// 2026-12-21 (user): reasons for each area, in the user's own words (docs/DISCRETION_NOTES.md). Daily/weekly direction and MA are computed by Claude.
const WHYG = [['押しの場所', ['推進TL', 'H4 出入口', 'H4 砦', 'H4 2回反発ライン', '日足 水平線', 'H1 水平線', 'ネックライン']],
  ['押しの終わり', ['H4 調整TLブレイク', 'H1 調整TLブレイク', 'H1 ダウ転換・逆三尊', 'リターンムーブ', '調整TLブレイク']],
  ['M15 のきっかけ', ['M15 調整TLブレイク', 'M15 ダウ転換', 'M15 ダブルボトム']],
  ['場面', ['H4 転換後の初動', 'トレンド途中の押し', 'H1 GC 後 1・2 回目', '持ち合い（三角）ブレイク', 'H4 の調整を取る（逆張り）', '日足レンジ']]];
// 2026-12-22 (user agreed): for the pinpoint ▲▼ — what set off the entry, and where it was (one tap each, can be left empty)
const WHYP = [['きっかけ', ['H1 調整TLブレイク', 'M15 調整TLブレイク', 'M15 ダウ転換', 'ダブルボトム・トップ', 'ラインで反発', 'その他']],
  ['場所', ['推進TL', '水平線', '前の高値・安値', 'MA', 'なし']]];
const WHY = WHYG.flatMap(g => g[1]).concat(WHYP.flatMap(g => g[1]).filter(w => !WHYG.some(g => g[1].includes(w))));
const KEEP = ['eb', 'es', 'pb', 'ps', 'x', 'sl'];          // what goes to the sheet
const SIDE = {eb: '買い', es: '売り', pb: '買い点', ps: '売り点', x: '決済', sl: '損切り'};
const SYMS = ['EURUSD', 'USDJPY', 'GBPUSD', 'AUDUSD', 'NZDUSD', 'USDCAD', 'USDCHF', 'EURJPY', 'GBPJPY', 'AUDJPY', 'NZDJPY', 'CADJPY', 'CHFJPY', 'EURAUD', 'EURNZD', 'GBPAUD',
  'AUDCAD', 'AUDCHF', 'CADCHF', 'NZDCAD', 'NZDCHF', 'GOLD', 'SILVER', 'BTCUSD', 'US500', 'US30', 'US100', 'JP225'];
const SPAN = {D1: 120, H4: 25, H1: 6, M15: 1.5};   // days shown when jumping
const $ = id => document.getElementById(id);
const S = {rp: {on: false, t: 0}, dow: {}, sym: 'EURUSD', tf: 'H4', data: {}, dec: {}, objs: {}, hist: {}, focus: null, pick: -1, saved: {}, db: null, mcp: null};
const tstr = ChartCore.tstr;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
function decX(e, dig) { if (!e || !e[0]) return null; const n = e[0].length, k = Math.pow(10, dig), T = new Array(n), O = new Array(n), H = new Array(n), L = new Array(n), C = new Array(n);
  let t = 0, c = 0; for (let i = 0; i < n; i++) { t += e[0][i]; c += e[1][i]; T[i] = t; C[i] = c / k; O[i] = (c + e[2][i]) / k; H[i] = (c + e[3][i]) / k; L[i] = (c + e[4][i]) / k; }
  return {T, O, H, L, C, dig}; }
const objs = () => (S.objs[S.sym] = S.objs[S.sym] || []);
const fullBars = () => { const d = S.data[S.sym]; if (!d) return null; const k = S.sym + S.tf; if (!S.dec[k]) S.dec[k] = decX(d[S.tf], d.dig); return S.dec[k]; };
const TFM = {M15: 15, H1: 60, H4: 240, D1: 1440};
// 2026-12-21 (user): replay. Only bars that have closed by the cursor are shown, in every timeframe.
function rpCount(B, tf) { const T = B.T, t = S.rp.t - TFM[tf]; let lo = 0, hi = T.length; while (lo < hi) { const m = (lo + hi) >> 1; if (T[m] <= t) lo = m + 1; else hi = m; } return lo; }
const bars = () => { const B = fullBars(); if (!B || !S.rp.on) return B; const n = rpCount(B, S.tf), k = S.sym + S.tf + ':' + n;
  if (S.rpCache && S.rpCache.k === k) return S.rpCache.B;
  const R = {T: B.T.slice(0, n), O: B.O.slice(0, n), H: B.H.slice(0, n), L: B.L.slice(0, n), C: B.C.slice(0, n), dig: B.dig}; S.rpCache = {k, B: R}; return R; };
// lines drawn in replay keep the cursor time when drawn (rt) and when ended (rend); in replay only those alive at the cursor are shown
// 2026-12-24 (user): hide the lines drawn before a cut-off time (set on the first press) so a new replay starts clean; nothing is deleted
S.hideOld = (() => { try { return localStorage.getItem('hideOld') === '1'; } catch (e) { return false; } })(); S.hideBefore = (() => { try { return localStorage.getItem('hideBefore') || ''; } catch (e) { return ''; } })();
const OLDT = ['t', 'b', 'eb', 'es', 'x'];
// 2026-12-24 (user): while a line check is open, nothing else is drawn but that line (and your own take-over of it)
const lnOnly = () => S.rp.on && S.lookSel && S.lookSel.ln;
const alive = l => lnOnly() ? (!l.no && (l.pk === S.lookSel.ln.pk || l.id === S.lookSel.ln.uid || (l.chk && l.chk === S.lookSel.id))) : l.no ? false : (S.hideOld && S.hideBefore && OLDT.includes(l.type) && String(l.at || '') < S.hideBefore) ? false : S.rp.on ? (l.rt != null && l.rt <= S.rp.t && (l.rend == null || l.rend > S.rp.t)) : l.rend == null;
const chart = ChartCore.create($('cv'), {
  key: () => S.sym + '|' + S.tf, bars, tf: () => S.tf, lines: objs, hist: () => (S.hist[S.sym] = S.hist[S.sym] || {}),
  focus: () => S.focus, vis: alive, tap: (t, q) => rpTap(t) || lkTap(q) || ptlTap(q), overlay: (x, G) => { drawPtl(x, G); drawDow(x, G); drawPick(x, G); drawLook(x, G); drawTurns(x, G); if (S.rp.on) return; drawEA(x, G); drawPair(x, G); drawNew(x, G); drawZone(x, G); }, softDelete: l => { if (l.src !== 'ptl' && l.src !== 'ctl') return false; l.no = ChartCore.nowJ(); if (S.rp.on) l.not = S.rp.t; return true; }, changed: () => { rpStamp(); stamp(); saveSoon(); renderSel(); renderList(); },
  picked: k => { S.pick = k; renderSel(); renderList(); }, empty: () => S.data[S.sym] ? 'データなし' : 'チャートを読み込み中…'});
// ---------------------------------------------------------------- replay (2026-12-21, user)
function rpStamp() { for (const l of objs()) { if (l.rt != null || l.hs) continue; if (S.rp.on) { l.rt = S.rp.t; l.rtf = S.tf; if (lnOnly() && !l.chk && !(S.lookOld && S.lookOld.has(l))) l.chk = S.lookSel.id; } else l.hs = 1; } }
function rpShow() { $('rpCtl').hidden = !S.rp.on; $('rpOn').textContent = S.rp.on ? '■ リプレイ終了' : '▶ リプレイ'; $('rpOn').classList.toggle('on', S.rp.on);
  $('rpNow').textContent = S.rp.on ? '今：' + tstr(S.rp.t).slice(0, 16) + '（日本時間）' : ''; try { localStorage.setItem('rp_' + S.sym, String(S.rp.t)); } catch (e) {} }
function rpStart(t) { S.rp.on = true; S.rp.t = t; S.rpCache = null; chart.select(-1); S.focus = {a: t - SPAN[S.tf] * 1440, b: t}; chart.resetView(); rpShow(); renderSel(); }
// steps go by bars, not by clock time: over a weekend or a gap in the data the next press still shows the next bar
function rpMove(dt) { const F = fullBars(), tf = TFM[S.tf]; if (!F) return; const B0 = bars(), n0 = B0 ? B0.T.length : 0, N = F.T.length; let t = S.rp.t + dt;
  const c0 = rpCount(F, S.tf); S.rp.t = t; const c1 = rpCount(F, S.tf);
  if (dt > 0 && c1 === c0 && c0 < N) t = F.T[c0] + tf;                 // nothing new (weekend / gap): jump to the next bar
  else if (dt < 0 && c1 === c0 && c0 > 1) t = F.T[c0 - 1];             // nothing hidden: hide the last bar
  S.rp.t = t; S.rpCache = null; const B1 = bars(); chart.follow((B1 ? B1.T.length : 0) - n0, n0); rpShow(); }
function rpBar(k) { const F = fullBars(); if (!F) return; const c = rpCount(F, S.tf), N = F.T.length, tf = TFM[S.tf];
  if (k > 0 && c < N) rpMove(F.T[c] + tf - S.rp.t); else if (k < 0 && c > 1) rpMove(F.T[c - 1] - S.rp.t); }
// start: press 「▶ リプレイ」, then press the chart — that bar and everything right of it are hidden (a vertical line follows the mouse)
function rpSaved() { try { return +localStorage.getItem('rp_' + S.sym) || null; } catch (e) { return null; } }
function rpPickShow() { $('rpOn').textContent = S.rp.pick ? '× やめる' : '▶ リプレイ'; $('rpOn').classList.toggle('on', !!S.rp.pick); $('rpCont').hidden = !(S.rp.pick && rpSaved());
  if (S.rp.pick) { $('rpNow').textContent = 'チャートの開始位置を押してください（縦線の所から先を隠す）'; $('rpCtl').hidden = false; }
  document.querySelectorAll('#rpCtl button').forEach(b => { b.hidden = !!S.rp.pick; }); chart.draw(); }
$('rpOn').onclick = () => { if (S.rp.on) { S.rp.on = false; S.rpCache = null; chart.resetView(); rpShow(); return; }
  S.rp.pick = !S.rp.pick; if (!S.rp.pick) { rpShow(); } rpPickShow(); };
$('rpCont').onclick = () => { const t = rpSaved(); S.rp.pick = false; rpPickShow(); if (t) rpStart(t); };
const HOLD = [2008, 2015, 2020];     // 2026-12-22 (user agreed): kept back for the final one-time check — no replay there (EURUSD), and GBPUSD as a whole
function rpTap(t) { if (!S.rp.pick) return false; const y = new Date(t * 60000).getUTCFullYear();
  if (HOLD.includes(y) || S.sym === 'GBPUSD') { $('rpNow').textContent = (S.sym === 'GBPUSD' ? 'GBPUSD' : y + ' 年') + 'は最後の検証用に残しています。別の所を押してください'; return true; } S.rp.pick = false; rpPickShow(); rpStart(t); return true; }
function drawPick(x, G) { if (!S.rp.pick) return; const c = chart.cross(); if (!c) return; const i = Math.max(0, Math.min(G.n - 1, Math.round(G.toI(c.x)))), xx = G.tx(G.T[i]);
  x.strokeStyle = '#f59e0b'; x.lineWidth = 2; x.setLineDash([]); x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, G.H - G.padB); x.stroke(); x.lineWidth = 1;
  x.fillStyle = 'rgba(245,158,11,.10)'; x.fillRect(xx, 0, G.W - G.padR - xx, G.H - G.padB); x.fillStyle = '#f59e0b'; x.font = '11px sans-serif'; x.fillText('ここから先を隠す ' + tstr(G.T[i]).slice(0, 16), xx + 4, 14); }
// step buttons: one step on press, then keep stepping while held
let rpHold = null;
function rpStep(b) { if (b.dataset.rs) rpBar(+b.dataset.rs); else if (b.dataset.rh) rpMove(+b.dataset.rh * 60); }
function rpStop() { if (rpHold) { clearTimeout(rpHold); rpHold = null; } }
$('rpCtl').addEventListener('pointerdown', e => { const b = e.target.closest('button[data-rs],button[data-rh]'); if (!b || e.button > 0) return; e.preventDefault(); rpStop(); rpStep(b);
  const loop = () => { rpStep(b); rpHold = setTimeout(loop, 70); }; rpHold = setTimeout(loop, 400); });
['pointerup', 'pointerleave', 'pointercancel', 'blur'].forEach(ev => $('rpCtl').addEventListener(ev, rpStop, true)); addEventListener('pointerup', rpStop);
$('rpCtl').addEventListener('contextmenu', e => { if (e.target.closest('button[data-rs],button[data-rh]')) e.preventDefault(); });
$('rpCtl').onclick = e => { const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.rs || b.dataset.rh) { if (e.detail === 0) rpStep(b); return; }
  else if (b.id === 'rpEnd') { const l = selObj(); if (!l) { say2('先に線を選んでください'); return; } l.rend = S.rp.t; l.at2 = ChartCore.nowJ(); chart.select(-1); saveSoon(); renderList(); chart.draw(); } };
addEventListener('keydown', e => { if (!S.rp.on || /INPUT|TEXTAREA|SELECT/.test((e.target || {}).tagName || '')) return;
  if (e.key === 'ArrowRight' && !e.ctrlKey) { e.preventDefault(); rpBar(1); } else if (e.key === 'ArrowLeft' && !e.ctrlKey) { e.preventDefault(); rpBar(-1); } });
function say2(t) { $('rpNow').textContent = t; $('rpCtl').hidden = false; setTimeout(rpShow, 1800); }
// Dow overlay per timeframe (D1 / H4 / H1 / M15 buttons, any chart TF): confirmed swings and the protected low / high, as known at the cursor (or the right edge)
const DOWC = {D1: '#ef4444', H4: '#22c55e', H1: '#38bdf8', M15: '#f472b6'}, DOWN = {D1: '日足', H4: 'H4', H1: 'H1', M15: 'M15'};
// 2026-12-22 (user): one button; it shows the Dow of the timeframe on screen only
S.dowOn = (() => { try { return localStorage.getItem('dowOne') !== '0'; } catch (e) { return true; } })();
function dowBtns() { $('dowBtn').classList.toggle('on', S.dowOn); }
async function loadDow(sym, tf) { const k = sym + '_' + tf; if (k in S.dow) return; S.dow[k] = null; try { const r = await fetch('data/dow_' + k + '.json'); if (r.ok) S.dow[k] = await r.json(); } catch (e) {} chart.draw(); }
function loadDows(sym) { if (S.dowOn) loadDow(sym, S.tf); }
$('dowBtn').onclick = () => { S.dowOn = !S.dowOn; try { localStorage.setItem('dowOne', S.dowOn ? '1' : '0'); } catch (er) {} dowBtns(); loadDows(S.sym); chart.draw(); };
dowBtns();
const upTo = (A, k, t) => { let lo = 0, hi = A.length; while (lo < hi) { const m = (lo + hi) >> 1; if (A[m][k] <= t) lo = m + 1; else hi = m; } return lo; };
// 2026-12-22 (user): auto propulsion lines, H4 and D1 (made by long20/mkptl.py; rows [from, to, ta, pa, tb, pb, side, broken_at])
S.ptlOn = (() => { try { return localStorage.getItem('ptlOn') === '1'; } catch (e) { return false; } })(); S.ptl = {};
// 2026-12-24 (user): also the auto correction lines (long20/mkctl.py, same rows), and every timeframe at once, whatever chart is shown
async function loadPtl(sym) { if (sym in S.ptl) return; S.ptl[sym] = null; const g = async f => { try { const r = await fetch('data/' + f + '_' + sym + '.json'); return r.ok ? await r.json() : {}; } catch (e) { return {}; } };
  const [p, c] = await Promise.all([g('ptl'), g('ctl')]); S.ptl[sym] = {p, c}; chart.draw(); }
function ptlBtns() { $('ptlBtn').classList.toggle('on', S.ptlOn); }
$('ptlBtn').onclick = () => { S.ptlOn = !S.ptlOn; try { localStorage.setItem('ptlOn', S.ptlOn ? '1' : '0'); } catch (er) {} ptlBtns(); chart.draw(); };
ptlBtns();
function oldBtns() { $('oldBtn').classList.toggle('on', S.hideOld); $('oldBtn').textContent = S.hideOld ? '前の線を隠し中（' + S.hideBefore.slice(5) + ' より前）' : '前の線を隠す'; }
$('oldBtn').onclick = () => { S.hideOld = !S.hideOld; if (S.hideOld && !S.hideBefore) S.hideBefore = ChartCore.nowJ(); try { localStorage.setItem('hideOld', S.hideOld ? '1' : '0'); localStorage.setItem('hideBefore', S.hideBefore); } catch (er) {} oldBtns(); renderList(); chart.draw(); };
oldBtns();
function drawPtl(x, G) { if (!S.ptlOn || lnOnly()) return; if (!(S.sym in S.ptl)) { loadPtl(S.sym); return; } const D = S.ptl[S.sym]; if (!D) return;
  const now = S.rp.on ? S.rp.t : G.toT(G.W - G.padR), R = G.W - G.padR; S.ptlVis = [];
  const took = new Set(objs().filter(o => o.src === 'ptl' || o.src === 'ctl').map(o => o.pk));       // auto lines the user has taken over, or deleted as not needed (12/24: kept with l.no so they stay hidden and count as 使わなかった)
  for (const kd of ['p', 'c']) for (const tf of ['D1', 'H4', 'H1', 'M15']) { const A = (D[kd] || {})[tf] || [], k = upTo(A, 0, now) - 1, col = DOWC[tf], pre = kd === 'c' ? 'c:' : '';
    for (let i = k; i >= Math.max(0, k - 40); i--) { const r = A[i]; if (!(r[0] <= now && now < r[1]) || took.has(pre + tf + ':' + r[2] + ':' + r[4])) continue;
      // 12/24: drawn straight through the two points on the chart (linear in bars, as your own lines and MT5), so a tapped line stays put
      const x1 = G.tx(r[2]), y1 = G.Y(r[3]), xb = G.tx(r[4]), yb = G.Y(r[5]), x2 = Math.min(R, G.tx(now)), y2 = xb - x1 > 0.5 ? y1 + (yb - y1) * (x2 - x1) / (xb - x1) : yb;
      S.ptlVis.push({tf, r, kd, x1, y1, x2, y2}); x.globalAlpha = kd === 'c' ? 0.8 : 1;
      x.strokeStyle = col; x.lineWidth = {D1: 2.2, H4: 1.8, H1: 1.4, M15: 1.1}[tf]; x.setLineDash(r[7] && r[7] <= now ? [3, 4] : []);
      x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke(); x.setLineDash([]); x.lineWidth = 1; x.globalAlpha = 1;
      x.fillStyle = col; x.font = '10px sans-serif'; x.fillText((tf === 'D1' ? '日足' : tf) + (kd === 'c' ? ' 調整TL（自動）' : ' 推進TL（自動）') + (r[7] && r[7] <= now ? '・割れ' : ''), Math.max(2, x2 - 140), y2 + ((r[6] > 0) === (kd !== 'c') ? 13 : -5)); } } }
// tap an auto line: it becomes the user's own line (same two points), selected, so it can be moved like any other line
// 2026-12-25 (user): in a check, tap a numbered auto line to make it yours — then drag its points to fix it, or 🗑 if it is not needed. Saved with the check.
function lkTap(q) { if (!lnOnly() || !S.lkVis || !S.lkVis.length) return false; let best = null, bd = 10;
  for (const v of S.lkVis) { const dx = v.x2 - v.x1, dy = v.y2 - v.y1, L2 = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((q.x - v.x1) * dx + (q.y - v.y1) * dy) / L2));
    const d = Math.hypot(q.x - (v.x1 + u * dx), q.y - (v.y1 + u * dy)); if (d < bd) { bd = d; best = v; } }
  if (!best) return false; const r = best.q, L = S.lookSel;
  objs().push({type: 't', tf: r.tf, t1: r.ta, p1: r.pa, t2: r.tb, p2: r.pb, at: ChartCore.nowJ(), id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), src: r.k === 'ctl' ? 'ctl' : 'ptl', pk: 'k:' + L.id + ':' + r.n, chk: L.id, rt: S.rp.t, rtf: S.tf, kn: r.n});
  stamp(); saveSoon(); renderList(); chart.select(objs().length - 1); renderSel(); return true; }
function ptlTap(q) { if (!S.ptlOn || !S.ptlVis || !S.ptlVis.length) return false; let best = null, bd = 8;
  for (const v of S.ptlVis) { const dx = v.x2 - v.x1, dy = v.y2 - v.y1, L2 = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((q.x - v.x1) * dx + (q.y - v.y1) * dy) / L2));
    const d = Math.hypot(q.x - (v.x1 + u * dx), q.y - (v.y1 + u * dy)); if (d < bd) { bd = d; best = v; } }
  if (!best) return false; const r = best.r;
  objs().push({type: 't', tf: best.tf, t1: r[2], p1: r[3], t2: r[4], p2: r[5], at: ChartCore.nowJ(), id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), src: best.kd === 'c' ? 'ctl' : 'ptl', pk: (best.kd === 'c' ? 'c:' : '') + best.tf + ':' + r[2] + ':' + r[4]});
  rpStamp(); stamp(); saveSoon(); renderList(); chart.select(objs().length - 1); renderSel(); return true; }
function drawDow(x, G) { const dwOnly = lnOnly() && S.lookSel.ln.dow; if (lnOnly() && !dwOnly) return;
  const now = S.rp.on ? S.rp.t : G.T[G.n - 1] + TFM[S.tf], a = G.toT(0), b = G.toT(G.W - G.padR), R = G.W - G.padR; let lab = 0;
  for (const tf of [S.tf]) { const D = S.dow[S.sym + '_' + tf]; if (!(S.dowOn || dwOnly) || !D) { if ((S.dowOn || dwOnly) && !(S.sym + '_' + tf in S.dow)) loadDow(S.sym, tf); continue; } const col = DOWC[tf], rad = {D1: 4, H4: 3.2, H1: 2.6, M15: 2}[tf];
    // pivots known by `now`; a later row with the same id relocates it. Only rows known after (a - span) can still be in view.
    const n = upTo(D.piv, 4, now), span = {D1: 120, H4: 30, H1: 10, M15: 4}[tf] * 1440, i0 = Math.max(0, upTo(D.piv, 4, a - span) - 1), pv = new Map();
    for (let i = i0; i < n; i++) pv.set(D.piv[i][0], D.piv[i]);
    x.fillStyle = col; for (const r of pv.values()) { if (r[2] < a - 2000 || r[2] > b) continue; const xx = G.tx(r[2]), yy = G.Y(r[3]); x.beginPath(); x.arc(xx, yy + (r[1] > 0 ? -(rad + 3) : rad + 3), rad, 0, 7); x.fill(); }
    const j = upTo(D.st, 0, now) - 1, st = j >= 0 ? D.st[j] : null; if (!st) continue;
    const yy = G.Y(st[2]), x0 = Math.max(0, G.tx(st[3])); x.strokeStyle = col; x.setLineDash([2, 4]); x.lineWidth = 1.3;
    x.beginPath(); x.moveTo(x0, yy); x.lineTo(R, yy); x.stroke(); x.setLineDash([]); x.lineWidth = 1; x.fillStyle = col; x.font = '10px sans-serif';
    x.fillText(DOWN[tf] + ' ' + (st[1] > 0 ? '上昇・押し安値' : '下降・戻り高値') + '（自動）', Math.max(2, R - 160), yy + (st[1] > 0 ? 12 : -4)); lab++; }
}
// ---------------------------------------------------------------- checklist (made by Claude when asked) + look-alike places with no mark
S.chk = {}; S.wn = {}; S.lookSel = null;
async function loadChk(sym) { if (sym in S.chk) { renderLook(); return; } S.chk[sym] = null;
  try { const r = await fetch('data/check_' + sym + '.json'); if (r.ok) S.chk[sym] = await r.json(); } catch (e) {}
  if (S.db && !S.wnLoaded) { S.wnLoaded = true; try { const sn = await S.db.collection('whynot').get(); for (const d of sn.docs) S.wn[d.id] = d.data() || {}; } catch (e) {} }
  if (S.db && !S.trLoaded) { S.trLoaded = true; try { const sn = await S.db.collection('turns').get(); for (const d of sn.docs) S.turns[d.id] = d.data() || {}; } catch (e) {} }
  renderLook(); renderSel(); chart.draw(); }
// 2026-12-22: where the user saw the H4 trend turn (one vertical line per turn), so the auto H4 turn can be matched to theirs
S.turns = {};
function drawTurns(x, G) { if (lnOnly()) return; for (const [id, v] of Object.entries(S.turns || {})) { if (v.sym !== S.sym || (S.rp.on && v.t > S.rp.t)) continue; const xx = G.tx(v.t); if (xx < 0 || xx > G.W - G.padR) continue;
  const c = v.s > 0 ? '#f43f5e' : '#3b82f6'; x.strokeStyle = c; x.lineWidth = 2; x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, G.H - G.padB); x.stroke(); x.lineWidth = 1;
  x.fillStyle = c; x.font = '11px sans-serif'; x.fillText(v.s > 0 ? 'H4 上昇転換' : 'H4 下降転換', xx + 4, 42); } }

function chkHtml(items) { return items.map(([k, v]) => `<span class="${v ? 'y' : 'n'}">${v ? '✓' : '・'} ${esc(k)}</span>`).join('<br>'); }
function renderLook() { const C = S.chk[S.sym], xs = C ? C.look : []; $('lookCnt').textContent = xs.length;
  $('lookList').innerHTML = xs.length ? '<table>' + xs.map(x => { const n = S.wn[x.id]; return `<tr data-id="${x.id}" class="${S.lookSel && S.lookSel.id === x.id ? 'on' : ''}"><td>${x.s > 0 ? '<b class="side-b">買</b>' : '<b class="side-s">売</b>'}</td><td>${tstr(x.t).slice(0, 16)}</td><td class="st">${esc(x.kind || '')}</td><td>${n && n.note ? '✎ ' + esc(n.note.slice(0, 24)) : '<span class="st">まだ</span>'}</td></tr>`; }).join('') + '</table>' : '<div class="empty">まだありません（▲▼ を入れたら Claude に頼むと作ります）</div>';
  const x = S.lookSel; $('lookSel').hidden = !x; if (!x) return;
  $('lookTxt').innerHTML = x.pts ? `<div class="pts"><div class="hd">${x.s > 0 ? '買い' : '売り'}　${esc(x.when || tstr(x.t).slice(0, 16))}</div>` + x.pts.map(r => `<div class="row"><div class="k">${esc(r.k)}</div><div class="cs">` + r.c.map(c => `<span class="c ${esc(c.s || '')}">${esc(c.t)}${c.d ? '<small>' + esc(c.d) + '</small>' : ''}</span>`).join('') + '</div></div>').join('') + '</div>'
    : `<b>${x.s > 0 ? '買' : '売'} ${tstr(x.t).slice(0, 16)}</b>　${x.q ? esc(x.q) : '自動の下書き：' + esc(x.text)}`; $('lookChk').innerHTML = chkHtml(x.items);
  lookQ(x); if (document.activeElement !== $('lookNote')) $('lookNote').value = (S.wn[x.id] || {}).note || ''; }
$('lookList').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; const C = S.chk[S.sym]; S.lookSel = C.look.find(x => x.id === tr.dataset.id); S.lookOld = new Set(objs()); const L = S.lookSel;
  // 2026-12-24 (user): a line check opens in replay at the mark's time, on the line's timeframe, so only what could be seen then is on the chart
  if (L.ln) { const tf = L.ln.tf || (L.kind.includes('日足') ? 'D1' : 'H4'); if (S.tf !== tf) { S.tf = tf; tfBtns(); } S.rpCache = null; rpStart(L.t); renderLook(); return; }
  if (S.rp.on) { S.rp.on = false; S.rpCache = null; rpShow(); } goTo(S.lookSel.t); renderLook(); };
let wnT = null;
// 2026-12-24 (user): line check items — one tap answers 効いてる / いらない / 直す (then a word on where)
const QA = {ln: ['効いてる', 'いらない', '直す：'], u: ['点が違う：', '時間足が違う：', '自動に出ていない：', '自動の方が正しい'], v: ['ダウが点を取っていない：', '点の時間足が違う：', '自動の線が違う：', '自動の方が正しい'], s: ['全部要る', 'いらない：', '足りない線：'], r: ['(2) 要る', '(2) いらない（割れを認める）', '1点目を変える：', '2点目を変える：'], p: ['今の2点目でいい', '外側の点がいい', 'どちらでもいい', '別の所：'], q: ['入る', '入る（気になる所あり）：', '見送る（エリアが弱い・違う）', '見送る（調整が終わっていない）', '見送る（きっかけが違う）', '見送る（遅い・進みすぎ）', '見送る（目線が違う）', 'その他：']};
function lookQ(x) { const set = x && x.ln ? (x.id.includes('-Q') ? QA.q : x.id.includes('-R') ? QA.r : x.id.includes('-P') ? QA.p : x.id.includes('-S') ? QA.s : x.id.includes('-V') ? QA.v : x.id.includes('-U') ? QA.u : QA.ln) : null; $('lookQ').hidden = !set; if (!set) return;
  $('lookQ').innerHTML = set.map(q => '<button data-q="' + q + '">' + q.replace('：', '') + '</button>').join('');
  $('lookQ').querySelectorAll('button').forEach(b => b.onclick = () => { const n = $('lookNote'), all = QA.ln.concat(QA.u, QA.v, QA.s, QA.r, QA.p, QA.q), cut = v => { for (const a of all) if (v.startsWith(a)) return v.slice(a.length).trim(); return v; };
    n.value = b.dataset.q + (b.dataset.q.endsWith('：') ? '' : ' ') + cut(n.value); n.oninput(); if (b.dataset.q.endsWith('：')) n.focus(); }); }
$('lookNote').oninput = () => { const x = S.lookSel; if (!x) return; S.wn[x.id] = {sym: S.sym, t: x.t, s: x.s, note: $('lookNote').value, at: ChartCore.nowJ()}; $('lookSt').textContent = '未保存…'; clearTimeout(wnT);
  wnT = setTimeout(async () => { if (!S.db) { $('lookSt').textContent = '保存先に繋がっていません'; return; } try { await S.db.collection('whynot').doc(x.id).set(S.wn[x.id]); $('lookSt').textContent = '保存済み ' + ChartCore.nowJ().slice(11); renderLook(); } catch (e) { $('lookSt').textContent = '保存できませんでした'; } }, 900); };
function drawLook(x, G) { const L = S.lookSel; if (!L || (S.rp.on && L.t > S.rp.t)) return; const xx = G.tx(L.t); if (xx < 0 || xx > G.W - G.padR) return;
  x.strokeStyle = '#a855f7'; x.lineWidth = 2; x.setLineDash([5, 4]); x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, G.H - G.padB); x.stroke(); x.setLineDash([]); x.lineWidth = 1;
  x.fillStyle = '#a855f7'; x.font = '11px sans-serif'; x.fillText((L.pts ? 'あなたの印（' + (L.s > 0 ? '買' : '売') + '）' : (L.s > 0 ? '買' : '売') + '：' + (L.kind || '▲▼がない所')), xx + 4, 28);
  // 2026-12-24 (user): line check — the auto line in question, thick purple, only while it was shown (dashed once broken)
  if (L.ln && L.ln.pk !== '-') { const q = L.ln, R = G.W - G.padR, end = S.rp.on ? Math.min(q.t1, S.rp.t) : q.t1; if (!(S.rp.on && S.rp.t < q.t0)) {
    const x1 = G.tx(q.ta), y1 = G.Y(q.pa), xb = G.tx(q.tb), yb = G.Y(q.pb), Y = xx => xb - x1 > 0.5 ? y1 + (yb - y1) * (xx - x1) / (xb - x1) : yb;
    const xbr = q.br ? Math.min(R, G.tx(q.br)) : null, xe = Math.min(R, G.tx(end));
    x.strokeStyle = '#a855f7'; x.lineWidth = 3.5; x.beginPath(); x.moveTo(x1, y1); x.lineTo(xbr != null && xbr < xe ? xbr : xe, Y(xbr != null && xbr < xe ? xbr : xe)); x.stroke();
    if (xbr != null && xbr < xe) { x.setLineDash([4, 4]); x.beginPath(); x.moveTo(xbr, Y(xbr)); x.lineTo(xe, Y(xe)); x.stroke(); x.setLineDash([]); }
    x.fillStyle = '#a855f7'; for (const [px, py] of [[x1, y1], [xb, yb]]) { x.beginPath(); x.arc(px, py, 5, 0, 7); x.fill(); } x.lineWidth = 1;
    x.font = 'bold 12px sans-serif'; x.fillText(/-[UV]/.test(L.id) ? '一番近い自動の線' : L.kind.replace('線の確認（', '').replace('）', '') + '（自動）', Math.min(xe, R - 150) - 150, Y(Math.min(xe, R - 150)) - 8); } }
  // 2026-12-25 (user): spot check — every auto line on show at that moment, numbered (purple = 推進TL, orange = 調整TL; dashed once broken)
  S.lkVis = []; S.lkG = G;
  for (const q of (L.lns || [])) { if (S.rp.on && (S.rp.t < q.t0 || S.rp.t > q.t1)) continue; if (objs().some(o => o.pk === 'k:' + L.id + ':' + q.n)) continue; const R = G.W - G.padR, end = S.rp.on ? Math.min(q.t1, S.rp.t) : q.t1;
    const x1 = G.tx(q.ta), y1 = G.Y(q.pa), xb = G.tx(q.tb), yb = G.Y(q.pb), Y = xx => xb - x1 > 0.5 ? y1 + (yb - y1) * (xx - x1) / (xb - x1) : yb;
    const xbr = q.br ? Math.min(R, G.tx(q.br)) : null, xe = Math.min(R, G.tx(end)), col = q.k === 'alt' ? '#94a3b8' : q.k === 'hz' ? '#14b8a6' : q.k === 'ctl' ? '#f59e0b' : '#a855f7';
    S.lkVis.push({q, x1, y1, x2: xe, y2: Y(xe), xb, yb}); if (q.k === 'alt') x.setLineDash([7, 5]);
    x.strokeStyle = col; x.lineWidth = q.tf === 'H4' ? 3.5 : 2.2; x.beginPath(); x.moveTo(x1, y1); x.lineTo(xbr != null && xbr < xe ? xbr : xe, Y(xbr != null && xbr < xe ? xbr : xe)); x.stroke(); x.setLineDash([]);
    if (xbr != null && xbr < xe) { x.setLineDash([4, 4]); x.beginPath(); x.moveTo(xbr, Y(xbr)); x.lineTo(xe, Y(xe)); x.stroke(); x.setLineDash([]); }
    x.fillStyle = col; for (const [px, py] of [[x1, y1], [xb, yb]]) { x.beginPath(); x.arc(px, py, 4, 0, 7); x.fill(); } x.lineWidth = 1;
    const lx = Math.max(4, Math.min(xe, R - 40) - 34); x.font = 'bold 13px sans-serif'; x.fillText(q.k === 'alt' ? '外側で引くと' : '(' + q.n + ')', lx, Y(lx) - 6); }
  (L.marks || []).forEach((m, mi) => { if (S.rp.on && m.t > S.rp.t) return; const px = G.tx(m.t), py = G.Y(m.p); if (px < 0 || px > G.W - G.padR) return;
    x.strokeStyle = '#ef4444'; x.lineWidth = 3; x.beginPath(); x.arc(px, py, 13, 0, 7); x.stroke(); x.lineWidth = 1;
    x.font = 'bold 13px sans-serif'; const w = x.measureText(m.txt).width + 10, ty = (mi % 2 ? py + 20 : py - 38) < 4 ? py + 20 : mi % 2 ? py + 20 : py - 38; x.fillStyle = '#ef4444'; x.fillRect(px - w / 2, ty, w, 19); x.fillStyle = '#fff'; x.fillText(m.txt, px - w / 2 + 5, ty + 14); });
  // 2026-12-24 (user): the automatic reading drawn on the chart — ● wave start, ▲n start of M15 leg n, × the lower high that ended a leg
  for (const q of (L.pts || [])) { if (S.rp.on && q.t > S.rp.t) continue; const px = G.tx(q.t), py = G.Y(q.p); if (px < 0 || px > G.W - G.padR) continue;
    const col = q.k === 'w' ? '#0ea5e9' : q.k === 'leg' ? '#16a34a' : '#dc2626'; x.fillStyle = col; x.strokeStyle = col; x.lineWidth = 2; x.font = 'bold 12px sans-serif';
    const dy = (q.k === 'lh') === (L.s > 0) ? -12 : 14;
    if (q.k === 'w') { x.beginPath(); x.arc(px, py, 5, 0, 7); x.fill(); x.fillText('波の始まり', px + 7, py + dy); }
    else if (q.k === 'leg') { x.beginPath(); const d = L.s > 0 ? 1 : -1; x.moveTo(px, py + d * 4); x.lineTo(px - 6, py + d * 14); x.lineTo(px + 6, py + d * 14); x.closePath(); x.fill(); x.fillText('脚' + q.n, px + 8, py + d * 16); }
    else { x.beginPath(); x.moveTo(px - 5, py - 5); x.lineTo(px + 5, py + 5); x.moveTo(px + 5, py - 5); x.lineTo(px - 5, py + 5); x.stroke(); x.fillText('切り下げ', px + 7, py + dy); }
    x.lineWidth = 1; } }
// ---------------------------------------------------------------- TF / symbol / jump
$('tfs').innerHTML = ['D1', 'H4', 'H1', 'M15'].map(t => `<button data-tf="${t}">${t === 'D1' ? '日足' : t}</button>`).join('');
function tfBtns() { document.querySelectorAll('#tfs button').forEach(b => b.classList.toggle('on', b.dataset.tf === S.tf)); }
$('tfs').onclick = e => { const b = e.target.closest('button'); if (!b) return; const G = chart.G(); if (G) S.focus = {a: G.toT(0), b: G.toT(G.W - G.padR), exact: 1};      // keep the same time window, blank space on the right included
  S.tf = b.dataset.tf; tfBtns(); chart.resetView(); };
$('jump').onchange = () => { const v = $('jump').value; if (!v) return; goTo(Date.parse(v + 'T00:00:00Z') / 60000); };
$('sym').innerHTML = SYMS.map(s => `<option>${s}</option>`).join('');
const startM = () => Date.parse(((S.data[S.sym] || {}).start || '2021-12-01') + 'T00:00:00Z') / 60000;
function goTo(m) { const sp = SPAN[S.tf] * 1440; S.focus = {a: m - sp * 0.15, b: m + sp * 0.85}; chart.resetView(); }
function keepPos() { const G = chart.G(); if (!G || !S.data[S.sym]) return; try { localStorage.setItem('rvpos_' + S.sym, String(G.toT((G.W - G.padR) * 0.15))); localStorage.setItem('rvtf', S.tf); } catch (e) {} }
addEventListener('visibilitychange', keepPos); addEventListener('pagehide', keepPos);
async function loadSym(sym) {
  keepPos(); S.sym = sym; $('sym').value = sym; S.focus = null; renderList();
  if (!S.data[sym]) { $('range').textContent = '読み込み中…'; chart.resetView(); const r = await fetch('data/' + sym + '.json'); S.data[sym] = await r.json(); }
  if (S.sym !== sym) return; const d = S.data[sym], f = d.from || {};
  $('goOld').hidden = !d.old; $('range').textContent = (d.old ? `古い年：2003 年からあります（2018-11 までは別データ・Forex Tester、時刻は XM に合わせ済み）　` : '') + `XM（日本時間）振り返り ${d.start} 〜 ${d.to}　前の足：日足 ${f.D1} / H4 ${f.H4} / H1 ${f.H1} / M15 ${f.M15} から`;
  let pos = null; try { pos = +localStorage.getItem('rvpos_' + sym) || null; } catch (e) {}
  goTo(pos || startM()); renderList(); loadEA(sym); loadAuto(sym); loadPairs(sym); loadNew(sym); loadZone(sym); loadDows(sym); S.lookSel = null; loadChk(sym); S.rp.pick = false; if (S.rp.on) { S.rp.on = false; rpShow(); } }
$('goStart').onclick = () => goTo(startM());
$('goOld').onclick = () => { const d = S.data[S.sym]; if (d && d.old) goTo(Date.parse(d.old + 'T00:00:00Z') / 60000); };
$('goEnd').onclick = () => { S.focus = null; chart.resetView(); };
// ---------------------------------------------------------------- selected area: reasons + note
$('why').innerHTML = [['a', WHYG], ['p', WHYP]].map(([k, G]) => G.map(g => `<div class="wg" data-k="${k}"><span>${esc(g[0])}</span>` + g[1].map(w => `<button class="chip" data-w="${esc(w)}">${esc(w)}</button>`).join('') + '</div>').join('')).join('');
const selObj = () => objs()[S.pick];
function renderSel() {
  const l = selObj(), on = l && KEEP.includes(l.type); $('selEmpty').hidden = !!on; $('selBody').hidden = !on; if (!on) return;
  const dig = (S.data[S.sym] || {}).dig ?? 3, r = row(l, S.sym);
  $('selHead').innerHTML = `<span class="${l.type === 'eb' || l.type === 'pb' ? 'side-b' : l.type === 'es' || l.type === 'ps' ? 'side-s' : ''}">${SIDE[l.type]}</span> ${esc(S.sym)}`;
  $('selKv').textContent = l.type === 'eb' || l.type === 'es' ? `中心 ${r[3]} / ${r[4]}　幅 ${r[9]} 時間　${r[8]}〜${r[7]}` : `${r[3]} / ${r[4]}`;
  const area = l.type === 'eb' || l.type === 'es', pin = l.type === 'pb' || l.type === 'ps'; $('why').hidden = !(area || pin);
  document.querySelectorAll('#why .wg').forEach(g => { g.hidden = g.dataset.k !== (pin ? 'p' : 'a'); });
  $('note').placeholder = pin ? '入った理由（自由に。見ていた線・形など）' : 'エリアにした理由（自由に。線・形・大局など）';
  const au = (S.auto[S.sym] || {})[l.id]; $('selAuto').textContent = au ? `自動判定：${au.type}　（見つけた根拠：${au.all || 'なし'}）　環境：${au.env}` : (l.type === 'eb' || l.type === 'es' ? '自動判定：まだ（Claude に頼むと付きます）' : '');
  document.querySelectorAll('#why .wg:not([hidden]) .chip').forEach(b => b.classList.toggle('on', (l.why || []).includes(b.dataset.w)));
  if (document.activeElement !== $('note')) $('note').value = l.note || '';
  const ck = pin && S.chk[S.sym] && S.chk[S.sym].marks[l.id]; $('selChk').hidden = !pin;
  if (pin) $('selChk').innerHTML = ck ? `<b>チェック表（自動の下書き）</b><br>${esc(ck.text)}<br>${chkHtml(ck.items)}` : '<span class="st">チェック表：まだ（印を入れ終わったら Claude に頼むと付きます）</span>';
}
$('why').onclick = e => { const b = e.target.closest('button'), l = selObj(); if (!b || !l) return; const w = b.dataset.w, a = l.why || [];
  l.why = a.includes(w) ? a.filter(x => x !== w) : a.concat(w); stamp(l); saveSoon(); renderSel(); renderList(); };
$('note').oninput = () => { const l = selObj(); if (!l) return; l.note = $('note').value; stamp(l); saveSoon(); renderList(); };
function stamp(l) { const n = ChartCore.nowJ(); if (l) { l.at2 = n; return; } objs().forEach(o => { o.at = o.at || n; }); }
// ---------------------------------------------------------------- sheet row (A..P)
function row(l, sym) {
  const dig = (S.data[sym] || {}).dig ?? 3, f = p => p == null ? '' : +(+p).toFixed(dig), area = l.type === 'eb' || l.type === 'es', t2 = area && l.t2 != null ? l.t2 : l.t1, p2 = area && l.p2 != null ? l.p2 : l.p1;
  return [l.id, sym, SIDE[l.type] || l.type, tstr(Math.round((l.t1 + t2) / 2)), f((l.p1 + p2) / 2), area ? tstr(Math.min(l.t1, t2)) : '', area ? tstr(Math.max(l.t1, t2)) : '',
    area ? f(Math.max(l.p1, p2)) : '', area ? f(Math.min(l.p1, p2)) : '', area ? +(Math.abs(t2 - l.t1) / 60).toFixed(1) : '', (l.why || []).join('・'), l.note || '', l.tf || '', l.at || '', l.at2 || '', l.type];
}
// ---------------------------------------------------------------- list
const yr = l => tstr(l.t1).slice(0, 4);
function renderList() {
  const all = objs().filter(l => KEEP.includes(l.type)), ys = [...new Set(all.map(yr))].sort();
  const fy = $('fYear'), cy = fy.value; fy.innerHTML = '<option value="">全年</option>' + ys.map(y => `<option ${y === cy ? 'selected' : ''}>${y}</option>`).join('');
  const s = $('fSide').value, w = $('fWhy').value;
  const xs = all.filter(l => (!s || l.type === s) && (!cy || yr(l) === cy) && (!w || (l.why || []).includes(w))).sort((a, b) => b.t1 - a.t1);
  $('cnt').textContent = all.filter(l => l.type === 'eb' || l.type === 'es').length + ' エリア';
  const ls = objs();
  $('list').innerHTML = xs.length ? '<table>' + xs.map(l => { const r = row(l, S.sym); return `<tr data-id="${esc(l.id)}" class="${ls[S.pick] === l ? 'sel' : ''}"><td class="${l.type === 'eb' ? 'side-b' : l.type === 'es' ? 'side-s' : ''}">${SIDE[l.type]}</td><td>${r[3].slice(2)}</td><td>${r[4]}</td><td class="w">${esc(r[10] || r[11] || ((S.auto[S.sym] || {})[l.id] || {}).type || '')}</td></tr>`; }).join('') + '</table>'
    : '<div class="empty">まだありません。</div>';
}
$('fWhy').innerHTML += WHY.map(w => `<option>${esc(w)}</option>`).join('');
['fSide', 'fYear', 'fWhy'].forEach(id => $(id).onchange = renderList);
$('list').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; const ls = objs(), k = ls.findIndex(l => l.id === tr.dataset.id); if (k < 0) return; const l = ls[k];
  const span = SPAN[S.tf] * 1440, a = Math.min(l.t1, l.t2 ?? l.t1), b = Math.max(l.t1, l.t2 ?? l.t1);
  S.focus = {a: a - span / 2, b: Math.max(b, a) + span / 2}; chart.resetView(); chart.select(k); };
// ---------------------------------------------------------------- save: db (one document per symbol and year)
const docKey = (sym, y) => sym + '-' + y;
let saveT = 0, saving = false, again = false;
function saveSoon() { clearTimeout(saveT); saveT = setTimeout(save, 900); $('dbst').textContent = '未保存…'; $('dbst').className = 'st warn'; }
async function save() {
  if (!S.db) { $('dbst').textContent = '保存先なし（この画面だけ）'; $('dbst').className = 'st warn'; return; }
  if (saving) { again = true; return; } saving = true;
  try {
    const sym = S.sym, groups = {};
    for (const l of objs()) { if (l.type === 'm') continue; const c = {...l}; delete c.del; (groups[yr(l)] = groups[yr(l)] || []).push(c); }
    const keys = new Set([...Object.keys(groups), ...Object.keys(S.saved).filter(k => k.startsWith(sym + '-')).map(k => k.slice(sym.length + 1))]);
    for (const y of keys) { const id = docKey(sym, y), body = JSON.stringify(groups[y] || []); if (S.saved[id] === body) continue;
      if (groups[y] && groups[y].length) await S.db.collection('areas').doc(id).set({sym, year: y, objs: groups[y]}); else await S.db.collection('areas').doc(id).delete();
      if (groups[y] && groups[y].length) S.saved[id] = body; else delete S.saved[id]; }
    $('dbst').textContent = '保存済み ' + ChartCore.nowJ().slice(11); $('dbst').className = 'st ok'; sheetSoon();
  } catch (e) { $('dbst').textContent = '保存失敗：' + (e.code || e.message || e); $('dbst').className = 'st warn'; }
  saving = false; if (again) { again = false; save(); }
}
async function loadDb() {
  const t = setTimeout(() => { if (!S.db) { $('dbst').textContent = '保存先に繋がりません（描いても残りません）'; $('dbst').className = 'st warn'; } }, 10000);
  const claude = window.claude; const db = claude && await claude.use('db'); clearTimeout(t);
  if (!db) { $('dbst').textContent = '保存先に繋がりません（描いても残りません）'; $('dbst').className = 'st warn'; return; }
  try { const snap = await db.collection('areas').get(); const by = {};
    for (const d of snap.docs) { const v = d.data() || {}; S.saved[d.id] = JSON.stringify(v.objs || []); (by[v.sym] = by[v.sym] || []).push(...(v.objs || []).map(o => ({...o}))); }
    for (const k in by) { const cur = S.objs[k] || [], have = new Set(cur.map(o => o.id)); S.objs[k] = cur.concat(by[k].filter(o => !have.has(o.id))); }
    S.db = db; if (S.pairs[S.sym]) loadPairs(S.sym); if (S.nr[S.sym]) loadNew(S.sym); if (S.zr[S.sym]) loadZone(S.sym); $('dbst').textContent = '保存先 OK'; $('dbst').className = 'st ok'; chart.draw(); renderList(); if (objs().some(l => !S.saved[docKey(S.sym, yr(l))])) save();
  } catch (e) { $('dbst').textContent = '読み込み失敗：' + (e.code || e.message || e); $('dbst').className = 'st warn'; }
}
// ---------------------------------------------------------------- sheet: rewrite EA_EntryAreas!A2:P from every saved symbol
let shT = 0;
function sheetSoon() { clearTimeout(shT); shT = setTimeout(() => syncSheet(false), 4000); }
async function syncSheet(manual) {
  const claude = window.claude; if (!S.mcp) S.mcp = claude && await claude.use('mcp');
  if (!S.mcp) { $('shst').textContent = 'スプシ連携なし（Claude に「反映して」で反映）'; $('shst').className = 'st warn'; return; }
  if (!S.db) return;
  $('shst').textContent = 'スプシ反映中…'; $('shst').className = 'st';
  try {
    const snap = await S.db.collection('areas').get(), rows = [];
    for (const d of snap.docs) { const v = d.data() || {}; for (const l of v.objs || []) if (KEEP.includes(l.type)) rows.push(row(l, v.sym)); }
    rows.sort((a, b) => (a[1] + a[3]).localeCompare(b[1] + b[3]));
    await S.mcp.callTool('Google Sheets', 'batch_clear_values', {spreadsheetId: SHEET, ranges: [TAB + '!A2:P']});
    if (rows.length) await S.mcp.callTool('Google Sheets', 'update_values', {spreadsheetId: SHEET, range: `${TAB}!A2:P${rows.length + 1}`, values: rows});
    $('shst').textContent = `スプシ反映 ${rows.length} 行 ` + ChartCore.nowJ().slice(11); $('shst').className = 'st ok';
  } catch (e) { $('shst').textContent = 'スプシ反映失敗：' + (e.code || '') + ' ' + (e.message || ''); $('shst').className = 'st warn'; }
}
$('sync').onclick = () => syncSheet(true);
$('sym').onchange = () => loadSym($('sym').value);
// ---------------------------------------------------------------- EA trades (backtest) on the chart
const GN = ['H4 調整中（逆側 0.5ATR超）', 'H4 逆側（少し）', 'H4 順側（1ATRまで）', 'H4 順側（1ATR超）'];
S.ea = {}; S.selT = null; S.auto = {};
async function loadAuto(sym) { if (sym in S.auto) return; S.auto[sym] = {}; try { const r = await fetch('data/auto_' + sym + '.json'); if (r.ok) S.auto[sym] = await r.json(); } catch (e) {} if (S.sym === sym) { renderList(); renderSel(); } }
async function loadEA(sym) {
  if (!(sym in S.ea)) { S.ea[sym] = null; try { const r = await fetch('data/ea_' + sym + '.json'); if (r.ok) S.ea[sym] = (await r.json()).trades; } catch (e) {} }
  if (S.sym !== sym) return; const tr = S.ea[sym]; $('eaBox').hidden = !tr; if (!tr) return;
  $('eK').innerHTML = '<option value="">EA すべて</option>' + [...new Set(tr.map(x => x.k))].sort().map(k => `<option>${esc(k)}</option>`).join(''); renderEA(); chart.draw(); }
function eaRows() { const tr = S.ea[S.sym] || [], g = $('eG').value, r = $('eR').value, k = $('eK').value;
  return tr.filter(x => (g === '' || x.g === +g) && (!r || (r === 'w' ? x.R > 0 : x.R <= 0)) && (!k || x.k === k)); }
function renderEA() {
  const xs = eaRows(), sum = xs.reduce((a, x) => a + x.R, 0), win = xs.filter(x => x.R > 0).length;
  $('eaSum').textContent = `${xs.length} 回　合計 ${sum >= 0 ? '+' : ''}${sum.toFixed(1)}R　平均 ${(xs.length ? sum / xs.length : 0).toFixed(2)}R　勝率 ${xs.length ? Math.round(win / xs.length * 100) : 0}%`;
  $('eaList').innerHTML = '<table>' + xs.slice().sort((a, b) => b.t - a.t).map((x, i) => `<tr data-t="${x.t}" data-k="${esc(x.k)}" class="${S.selT && S.selT.t === x.t && S.selT.k === x.k ? 'sel' : ''}"><td>${tstr(x.t).slice(2, 13)}時</td><td>${esc(x.k)}</td><td class="${x.s > 0 ? 'side-b' : 'side-s'}">${x.s > 0 ? '買' : '売'}</td><td style="color:${x.R > 0 ? 'var(--ok)' : 'var(--buy)'}">${x.R > 0 ? '+' : ''}${x.R.toFixed(1)}R</td><td class="w">H4 ${x.d4 >= 0 ? '+' : ''}${x.d4}</td></tr>`).join('') + '</table>';
  const t = S.selT; $('eaSel').textContent = t ? `${tstr(t.t)} ${t.k}${t.src && t.src !== '本番' ? '（' + t.src + '）' : ''} ${t.s > 0 ? '買い' : '売り'} ${t.R > 0 ? '+' : ''}${t.R}R ｜ ${GN[t.g]} ｜ H4 MA20から ${t.d4} ATR・H1 MA20から ${t.d1} ATR ｜ 日足MA20/75 ${t.tr ? '順方向' : '逆方向'}` : '';
}
['eG', 'eR', 'eK'].forEach(id => $(id).onchange = () => { renderEA(); chart.draw(); }); $('eaShow').onchange = () => chart.draw();
$('eaList').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; const x = (S.ea[S.sym] || []).find(z => z.t === +tr.dataset.t && z.k === tr.dataset.k); if (!x) return;
  S.selT = x; const sp = SPAN[S.tf] * 1440; S.focus = {a: x.t - sp * 0.45, b: Math.max(x.xt, x.t) + sp * 0.15}; chart.resetView(); renderEA(); };
function drawEA(x, G) {
  const tr = S.ea[S.sym]; if (!tr || !$('eaShow').checked) return; const R = G.W - G.padR, xs = eaRows();
  for (const t of xs) { const ax = G.tx(t.t); if (ax < -20 || ax > R + 20) continue; const ay = G.Y(t.e), sel = S.selT === t, up = t.s > 0;
    if (sel) { x.setLineDash([4, 3]); x.lineWidth = 1.6; x.strokeStyle = t.R > 0 ? '#34d399' : '#f87171'; if (t.x != null) { x.beginPath(); x.moveTo(ax, ay); x.lineTo(G.tx(t.xt), G.Y(t.x)); x.stroke(); }
      if (t.sl != null) { x.strokeStyle = '#f87171'; x.beginPath(); x.moveTo(ax, G.Y(t.sl)); x.lineTo(ax + 60, G.Y(t.sl)); x.stroke(); } x.setLineDash([]); }
    const sz = sel ? 8 : 5, yy = up ? ay + 4 : ay - 4; x.fillStyle = up ? '#22c55e' : '#f59e0b'; x.beginPath();
    if (up) { x.moveTo(ax, yy); x.lineTo(ax - sz, yy + sz * 1.6); x.lineTo(ax + sz, yy + sz * 1.6); } else { x.moveTo(ax, yy); x.lineTo(ax - sz, yy - sz * 1.6); x.lineTo(ax + sz, yy - sz * 1.6); } x.fill();
    if (sel) { x.font = 'bold 11px sans-serif'; x.fillStyle = '#e2e8f0'; x.fillText(`${t.k} ${t.R > 0 ? '+' : ''}${t.R}R`, ax + 10, up ? yy + 22 : yy - 16); x.font = '10px sans-serif'; } }
  x.lineWidth = 1;
}

// ---------------------------------------------------------------- pair review: out-of-area loss vs the most similar in-area win
const PWHY = ['TLが効いていない', '水平線がない', 'ダウが崩れている', '上位足の位置が悪い', 'レンジ・もみ合い', '推進が弱い', '押しが浅すぎ', '時間帯・指標'];
const PFN = {'日足MA20との位置': '日足MA20から(ATR)', '日足MA差': '日足MA20-75差', 'H4MA75との位置': 'H4 MA75から', 'H4MA20との位置': 'H4 MA20から', 'H4ダウ': 'H4ダウ', '日足ダウ': '日足ダウ', '推進の大きさ_H4ATR': '推進(H4ATR)', '押しの深さ': '押しの深さ', '押しの長さ_時間': '押しの長さ(時間)', 'H4ストキャス': 'H4ストキャス'};
S.pairs = {}; S.pnotes = {}; S.psel = null; S.pside = 'out';
async function loadPairs(sym) {
  if (!(sym in S.pairs)) { S.pairs[sym] = null; try { const r = await fetch('data/pairs_' + sym + '.json'); if (r.ok) S.pairs[sym] = await r.json(); } catch (e) {} }
  if (S.sym !== sym) return; $('pairBox').hidden = !S.pairs[sym]; $('pairBar').hidden = true; if (!S.pairs[sym]) return;
  if (S.db && !S.pnLoaded) { S.pnLoaded = true; try { const sn = await S.db.collection('pairs').get(); for (const d of sn.docs) S.pnotes[d.id] = d.data() || {}; } catch (e) {} }
  renderPairs(); }
function pv(v) { return v == null ? '—' : (Math.round(v * 100) / 100).toString(); }
function renderPairs() {
  const P = S.pairs[S.sym]; if (!P) return;
  $('pairList').innerHTML = '<table>' + P.pairs.map(p => { const n = S.pnotes[p.id] || {}, done = (n.tags && n.tags.length) || n.note;
    return `<tr data-id="${esc(p.id)}" class="${S.psel === p ? 'sel' : ''}"><td>${esc(p.id.split('-')[1])}</td><td class="${p.out.s > 0 ? 'side-b' : 'side-s'}">${p.out.s > 0 ? '買' : '売'}</td><td style="color:#f87171">外 ${tstr(p.out.t).slice(2, 10)}</td><td style="color:#34d399">内 ${tstr(p.inn.t).slice(2, 10)} +${p.inn.R}R</td><td>${done ? '✔' : ''}</td></tr>`; }).join('') + '</table>';
  const p = S.psel; $('pairSel').hidden = !p; const k = p ? P.pairs.indexOf(p) : -1;
  $('pNum').textContent = p ? `P${k + 1} / ${P.pairs.length}` : `— / ${P.pairs.length}`;
  $('pVs').innerHTML = p ? `<span style="color:#f87171">外 ${tstr(p.out.t).slice(2, 16)} ${p.out.s > 0 ? '買' : '売'} ${p.out.R}R</span>　<span style="color:#34d399">内 ${tstr(p.inn.t).slice(2, 16)} ${p.inn.s > 0 ? '買' : '売'} +${p.inn.R}R</span>` : '◀ ▶ でペアを選ぶ';
  if (!p) { $('pairWhy').innerHTML = ''; return; }
  $('pOut').classList.toggle('on', S.pside === 'out'); $('pIn').classList.toggle('on', S.pside === 'in');
  $('pairKv').innerHTML = '<table style="border-collapse:collapse;font-size:11px"><tr><td></td><td style="color:#f87171;padding:0 8px">外</td><td style="color:#34d399;padding:0 8px">内</td></tr>' +
    `<tr><td>日時</td><td style="padding:0 8px">${tstr(p.out.t).slice(2, 16)}</td><td style="padding:0 8px">${tstr(p.inn.t).slice(2, 16)}</td></tr>` +
    `<tr><td>結果 / 損切り幅</td><td style="padding:0 8px">${p.out.R}R / ${p.out.pips}p</td><td style="padding:0 8px">+${p.inn.R}R / ${p.inn.pips}p</td></tr>` +
    P.feat.map(k => `<tr><td>${esc(PFN[k] || k)}</td><td style="padding:0 8px">${pv(p.out.f[k])}</td><td style="padding:0 8px">${pv(p.inn.f[k])}</td></tr>`).join('') + '</table>';
  const n = S.pnotes[p.id] || {}, tg = n.tags || [];
  $('pairWhy').innerHTML = PWHY.map(w => `<button class="chip ${tg.includes(w) ? 'on' : ''}" data-w="${esc(w)}">${esc(w)}</button>`).join('');
  if (document.activeElement !== $('pairNote')) $('pairNote').value = n.note || '';
}
function goPair() { const p = S.psel; if (!p) return; const x = S.pside === 'out' ? p.out : p.inn, sp = SPAN[S.tf] * 1440; S.focus = {a: x.t - sp * 0.5, b: x.t + sp * 0.5}; chart.resetView(); }
$('pairList').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; const P = S.pairs[S.sym]; S.nsel = null; renderNew(); S.psel = P.pairs.find(p => p.id === tr.dataset.id); S.pside = 'out'; $('pairBar').hidden = false; renderPairs(); goPair(); };
$('pOut').onclick = () => { S.pside = 'out'; renderPairs(); goPair(); };
$('pIn').onclick = () => { S.pside = 'in'; renderPairs(); goPair(); };
function stepPair(d) { const P = S.pairs[S.sym]; if (!P) return; const k = S.psel ? P.pairs.indexOf(S.psel) : -1, n = P.pairs.length; S.psel = P.pairs[((k + d) % n + n) % n]; S.pside = 'out'; renderPairs(); goPair(); }
$('pPrev').onclick = () => stepPair(-1); $('pNext').onclick = () => { if (!S.psel) stepPair(1); else stepPair(1); };
document.querySelectorAll('.side .card>h2').forEach(h => { const c = h.parentElement, key = 'rvclose_' + c.id; try { if (localStorage.getItem(key) === '1') c.classList.add('closed'); } catch (e) {}
  h.onclick = () => { c.classList.toggle('closed'); try { localStorage.setItem(key, c.classList.contains('closed') ? '1' : '0'); } catch (e) {} }; });
let pT = 0;
function savePair() { const p = S.psel; if (!p) return; clearTimeout(pT); $('pairSt').textContent = '未保存…';
  pT = setTimeout(async () => { if (!S.db) { $('pairSt').textContent = '保存先に繋がりません'; return; }
    try { await S.db.collection('pairs').doc(p.id).set({sym: S.sym, id: p.id, tags: S.pnotes[p.id].tags || [], note: S.pnotes[p.id].note || '', at: ChartCore.nowJ()}); $('pairSt').textContent = '保存済み ' + ChartCore.nowJ().slice(11); renderPairs(); }
    catch (e) { $('pairSt').textContent = '保存失敗：' + (e.code || e.message || e); } }, 700); }
$('pairWhy').onclick = e => { const b = e.target.closest('button'); if (!b || !S.psel) return; const n = S.pnotes[S.psel.id] = S.pnotes[S.psel.id] || {}, tg = n.tags = n.tags || [], w = b.dataset.w;
  const k = tg.indexOf(w); if (k >= 0) tg.splice(k, 1); else tg.push(w); renderPairs(); savePair(); };
$('pairNote').oninput = () => { if (!S.psel) return; (S.pnotes[S.psel.id] = S.pnotes[S.psel.id] || {}).note = $('pairNote').value; savePair(); };
function drawPair(x, G) {
  const p = S.psel; if (!p || !S.pairs[S.sym] || !S.pairs[S.sym].pairs.includes(p)) return; const R = G.W - G.padR, Hb = G.H - G.padB;
  for (const [t, c, lb, cur] of [[p.out, '#f87171', `外：ここで入って負け ${p.out.R}R`, S.pside === 'out'], [p.inn, '#34d399', `内：ここで入って勝ち +${p.inn.R}R`, S.pside === 'in']]) {
    const ax = G.tx(t.t); if (ax < -40 || ax > R + 40) continue; const ay = G.Y(t.e), up = t.s > 0, a = cur ? 1 : 0.35;
    x.globalAlpha = cur ? 0.13 : 0.05; x.fillStyle = c; x.fillRect(ax - Math.max(14, G.bw * 6), 0, Math.max(28, G.bw * 12), Hb); x.globalAlpha = a;
    x.strokeStyle = c; x.lineWidth = 1.5; x.beginPath(); x.moveTo(ax - 40, ay); x.lineTo(ax + 80, ay); x.stroke();
    x.setLineDash([5, 4]); x.beginPath(); x.moveTo(ax - 40, G.Y(t.sl)); x.lineTo(ax + 80, G.Y(t.sl)); x.stroke(); x.setLineDash([]);
    x.font = '10px sans-serif'; x.fillStyle = c; x.fillText('損切り', ax + 84, G.Y(t.sl) + 3); x.fillText('入り', ax + 84, ay + 3);
    const sz = cur ? 11 : 7, yy = up ? ay + 6 : ay - 6; x.beginPath();
    if (up) { x.moveTo(ax, yy); x.lineTo(ax - sz, yy + sz * 1.6); x.lineTo(ax + sz, yy + sz * 1.6); } else { x.moveTo(ax, yy); x.lineTo(ax - sz, yy - sz * 1.6); x.lineTo(ax + sz, yy - sz * 1.6); } x.fill();
    x.font = 'bold 13px sans-serif'; const tw = x.measureText(lb).width + 12, ty = up ? Math.min(Hb - 24, yy + sz * 1.6 + 8) : Math.max(4, yy - sz * 1.6 - 30), tx0 = Math.min(R - tw - 2, Math.max(2, ax - tw / 2));
    x.fillStyle = c; x.fillRect(tx0, ty, tw, 22); x.fillStyle = '#0a0f1a'; x.fillText(lb, tx0 + 6, ty + 16); x.globalAlpha = 1; }
  x.lineWidth = 1;
}

// ---------------------------------------------------------------- automatic ideal zones outside the areas: 👍 / 👎 + note (db collection 'ideal')
S.zr = {}; S.znotes = {}; S.zsel = null;
async function loadZone(sym) {
  if (!(sym in S.zr)) { S.zr[sym] = null; try { const r = await fetch('data/ideal_' + sym + '.json'); if (r.ok) S.zr[sym] = await r.json(); } catch (e) {} }
  if (S.sym !== sym) return; $('zBox').hidden = $('zBar').hidden = !S.zr[sym]; if (!S.zr[sym]) return;
  if (S.db && !S.znLoaded) { S.znLoaded = true; try { const sn = await S.db.collection('ideal').get(); for (const d of sn.docs) S.znotes[d.id] = d.data() || {}; } catch (e) {} }
  renderZone(); }
function zKey(x) { return S.sym + '-' + x.id; }
function renderZone() {
  const D = S.zr[S.sym]; if (!D) return; const xs = D.zones, done = xs.filter(x => (S.znotes[zKey(x)] || {}).mark).length;
  $('zSum').textContent = `ルール ${D.rule}：2021-12〜 の自動ゾーン ${D.total} 個のうち、エリア外 ${D.total_out} 個 → ここに ${xs.length} 個　チェック済み ${done} / ${xs.length}`;
  $('zList').innerHTML = '<table>' + xs.map(x => { const n = S.znotes[zKey(x)] || {};
    return `<tr data-id="${esc(x.id)}" class="${S.zsel === x ? 'sel' : ''}"><td>${esc(x.id)}</td><td>${tstr(x.t).slice(2, 10)}</td><td class="${x.s > 0 ? 'side-b' : 'side-s'}">${x.s > 0 ? '買' : '売'}</td><td>${x.hrs}時間</td><td>${x.days}日で到達</td><td>${n.mark === 'ok' ? '👍' : n.mark === 'ng' ? '👎' : ''}</td></tr>`; }).join('') + '</table>';
  const x = S.zsel, k = x ? xs.indexOf(x) : -1; $('zNum').textContent = x ? `${x.id}（${k + 1}/${xs.length}）` : `— / ${xs.length}`;
  if (!x) { $('zInfo').textContent = '◀ ▶ でゾーンを選ぶ'; $('zOk').classList.remove('on'); $('zNg').classList.remove('on'); return; }
  $('zInfo').innerHTML = `<b class="${x.s > 0 ? 'side-b' : 'side-s'}">${x.s > 0 ? '買い' : '売り'}</b> ${tstr(x.t).slice(0, 16)} 〜 ${tstr(x.b).slice(5, 16)}（${x.hrs}時間）　入り ${x.e}　→ ${x.days}日後に ${x.tg} 到達`;
  const n = S.znotes[zKey(x)] || {}; $('zOk').classList.toggle('on', n.mark === 'ok'); $('zNg').classList.toggle('on', n.mark === 'ng');
  if (document.activeElement !== $('zNote')) $('zNote').value = n.note || '';
}
function goZone() { const x = S.zsel; if (!x) return; const sp = SPAN[S.tf] * 1440; S.focus = {a: x.t - sp * 0.4, b: Math.max(x.tt, x.b) + sp * 0.15}; chart.resetView(); }
function pickZone(x) { S.zsel = x; S.nsel = null; S.psel = null; $('pairBar').hidden = true; if (S.pairs[S.sym]) renderPairs(); if (S.nr[S.sym]) renderNew(); renderZone(); goZone(); }
function stepZone(d) { const xs = (S.zr[S.sym] || {}).zones || []; if (!xs.length) return; const k = S.zsel ? xs.indexOf(S.zsel) : -1, n = xs.length; pickZone(xs[k < 0 ? (d > 0 ? 0 : n - 1) : ((k + d) % n + n) % n]); }
$('zPrev').onclick = () => stepZone(-1); $('zNext').onclick = () => stepZone(1);
$('zList').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; pickZone(S.zr[S.sym].zones.find(x => x.id === tr.dataset.id)); };
let zT = 0;
function saveZone() { const x = S.zsel; if (!x) return; const key = zKey(x), n = S.znotes[key]; clearTimeout(zT); $('zSt').textContent = '未保存…';
  zT = setTimeout(async () => { if (!S.db) { $('zSt').textContent = '保存先に繋がりません'; return; }
    try { await S.db.collection('ideal').doc(key).set({sym: S.sym, id: x.id, mark: n.mark || '', note: n.note || '', at: ChartCore.nowJ()}); $('zSt').textContent = '保存済み ' + ChartCore.nowJ().slice(11); renderZone(); }
    catch (e) { $('zSt').textContent = '保存失敗：' + (e.code || e.message || e); } }, 600); }
function markZone(m) { const x = S.zsel; if (!x) return; const n = S.znotes[zKey(x)] = S.znotes[zKey(x)] || {}; n.mark = n.mark === m ? '' : m; renderZone(); saveZone(); }
$('zOk').onclick = () => markZone('ok'); $('zNg').onclick = () => markZone('ng');
$('zNote').oninput = () => { const x = S.zsel; if (!x) return; const n = S.znotes[zKey(x)] = S.znotes[zKey(x)] || {}; n.note = $('zNote').value; saveZone(); };
function drawZone(x, G) {
  const t = S.zsel; if (!t || !S.zr[S.sym] || !S.zr[S.sym].zones.includes(t)) return; const Hb = G.H - G.padB;
  const a = G.tx(t.t), b = Math.max(G.tx(t.b), a + 6), e = G.tx(t.tt), y = G.Y(t.e), up = t.s > 0;
  x.globalAlpha = 0.16; x.fillStyle = '#22d3ee'; x.fillRect(a, 0, b - a, Hb); x.globalAlpha = 1;
  x.strokeStyle = '#22d3ee'; x.lineWidth = 1.6; x.setLineDash([4, 4]); x.beginPath(); x.moveTo(a, y); x.lineTo(e, G.Y(t.tg)); x.stroke(); x.setLineDash([]);
  x.beginPath(); x.arc(e, G.Y(t.tg), 4, 0, 7); x.fillStyle = '#22d3ee'; x.fill();
  x.strokeStyle = '#f87171'; x.setLineDash([5, 4]); x.beginPath(); x.moveTo(a - 20, G.Y(t.sl)); x.lineTo(b + 40, G.Y(t.sl)); x.stroke(); x.setLineDash([]);
  const sz = 10, yy = up ? y + 5 : y - 5; x.fillStyle = '#22d3ee'; x.beginPath();
  if (up) { x.moveTo(a, yy); x.lineTo(a - sz, yy + sz * 1.6); x.lineTo(a + sz, yy + sz * 1.6); } else { x.moveTo(a, yy); x.lineTo(a - sz, yy - sz * 1.6); x.lineTo(a + sz, yy - sz * 1.6); } x.fill();
  const lb = `${t.id} ${up ? '買' : '売'}`; x.font = 'bold 13px sans-serif'; const tw = x.measureText(lb).width + 12, ty = up ? Math.min(Hb - 24, yy + sz * 1.6 + 8) : Math.max(4, yy - sz * 1.6 - 30);
  x.fillStyle = '#22d3ee'; x.fillRect(a - tw / 2, ty, tw, 22); x.fillStyle = '#0a0f1a'; x.fillText(lb, a - tw / 2 + 6, ty + 16); x.lineWidth = 1;
}
// ---------------------------------------------------------------- new research EA: every trade, 👍 / 💬 + note (db collection 'newea')
S.nr = {}; S.nnotes = {}; S.nsel = null;
const NRED = ['エリア外', 'エリアの後（遅れ）', 'エリア期間外の負け', '新しく入ったトレード'];
async function loadNew(sym) {
  if (!(sym in S.nr)) { S.nr[sym] = null; try { const r = await fetch('data/newea_' + sym + '.json'); if (r.ok) S.nr[sym] = await r.json(); } catch (e) {} }
  if (S.sym !== sym) return; $('nrBox').hidden = $('nrBar').hidden = !S.nr[sym]; if (!S.nr[sym]) return;
  if (S.db && !S.nnLoaded) { S.nnLoaded = true; try { const sn = await S.db.collection('newea').get(); for (const d of sn.docs) S.nnotes[d.id] = d.data() || {}; } catch (e) {} }
  renderNew(); }
function nKey(x) { return S.sym + '-' + x.id; }
function nRed(x) { return x.flag.some(f => NRED.includes(f)); }
function nRows() { const T = (S.nr[S.sym] || {}).trades || [], f = $('nFlt').value;
  return T.filter(x => !f || (f === 'r' ? nRed(x) : !(S.nnotes[nKey(x)] || {}).mark)); }
function renderNew() {
  const D = S.nr[S.sym]; if (!D) return; const T = D.trades, xs = nRows(), sum = T.reduce((a, x) => a + x.R, 0);
  const done = T.filter(x => (S.nnotes[nKey(x)] || {}).mark).length;
  $('nSum').textContent = `ルール ${D.rule || 'v1'}：${T.length} 回　合計 +${sum.toFixed(1)}R　勝率 ${Math.round(T.filter(x => x.R > 0).length / T.length * 100)}%　チェック済み ${done} / ${T.length}` + (D.gone && D.gone.length ? `　｜ 前のルールから外れた：${D.gone.join('・')}` : '');
  $('nList').innerHTML = '<table>' + xs.map(x => { const n = S.nnotes[nKey(x)] || {};
    return `<tr data-id="${esc(x.id)}" class="${S.nsel === x ? 'sel' : ''}"><td>${esc(x.id)}</td><td>${tstr(x.t).slice(2, 10)}</td><td class="${x.s > 0 ? 'side-b' : 'side-s'}">${x.s > 0 ? '買' : '売'}</td><td style="color:${x.R > 0 ? 'var(--ok)' : 'var(--buy)'}">${x.R > 0 ? '+' : ''}${x.R.toFixed(1)}R</td><td>${esc(x.area)}</td><td>${nRed(x) ? '<span class="tag r">要確認</span>' : x.flag.length ? '<span class="tag y">参考</span>' : ''}</td><td>${n.mark === 'good' ? '👍' : n.mark === 'look' ? '💬' : ''}</td></tr>`; }).join('') + '</table>';
  const x = S.nsel, k = x ? xs.indexOf(x) : -1; $('nNum').textContent = x ? `${x.id}（${k + 1}/${xs.length}）` : `— / ${xs.length}`;
  if (!x) { $('nInfo').textContent = '◀ ▶ でトレードを選ぶ'; $('nFlag').innerHTML = ''; $('nGood').classList.remove('on'); $('nLook').classList.remove('on'); return; }
  $('nInfo').innerHTML = `<b class="${x.s > 0 ? 'side-b' : 'side-s'}">${x.s > 0 ? '買い' : '売り'}</b> ${tstr(x.t).slice(0, 16)}　<b style="color:${x.R > 0 ? 'var(--ok)' : 'var(--buy)'}">${x.R > 0 ? '+' : ''}${x.R}R</b>（最大+${x.mfe}R / 前の決済なら ${x.R2 > 0 ? '+' : ''}${x.R2}R）　${esc(x.typ)}・押し${x.pb + 1}回目　損切り ${esc(x.stop)}　エリア：${esc(x.area)}　重なり：${esc(x.why.join('・'))}`;
  $('nFlag').innerHTML = x.flag.map(f => `<span class="tag ${NRED.includes(f) ? 'r' : 'y'}">${esc(f)}</span>`).join(' ');
  const n = S.nnotes[nKey(x)] || {}; $('nGood').classList.toggle('on', n.mark === 'good'); $('nLook').classList.toggle('on', n.mark === 'look');
  if (document.activeElement !== $('nNote')) $('nNote').value = n.note || '';
}
function goNew() { if (S.zsel) { S.zsel = null; renderZone(); } const x = S.nsel; if (!x) return; const sp = SPAN[S.tf] * 1440; S.focus = {a: x.t - sp * 0.4, b: Math.max(x.xt, x.t) + sp * 0.2}; chart.resetView(); }
function stepNew(d) { const xs = nRows(); if (!xs.length) return; const k = S.nsel ? xs.indexOf(S.nsel) : -1, n = xs.length; S.nsel = xs[k < 0 ? (d > 0 ? 0 : n - 1) : ((k + d) % n + n) % n]; S.psel = null; $('pairBar').hidden = true; if (S.pairs[S.sym]) renderPairs(); renderNew(); goNew(); }
$('nPrev').onclick = () => stepNew(-1); $('nNext').onclick = () => stepNew(1); $('nFlt').onchange = () => renderNew();
$('nList').onclick = e => { const tr = e.target.closest('tr'); if (!tr) return; S.nsel = (S.nr[S.sym].trades || []).find(x => x.id === tr.dataset.id); S.psel = null; $('pairBar').hidden = true; if (S.pairs[S.sym]) renderPairs(); renderNew(); goNew(); };
let nT = 0;
function saveNew() { const x = S.nsel; if (!x) return; const key = nKey(x), n = S.nnotes[key]; clearTimeout(nT); $('nSt').textContent = '未保存…';
  nT = setTimeout(async () => { if (!S.db) { $('nSt').textContent = '保存先に繋がりません'; return; }
    try { await S.db.collection('newea').doc(key).set({sym: S.sym, id: x.id, mark: n.mark || '', note: n.note || '', at: ChartCore.nowJ()}); $('nSt').textContent = '保存済み ' + ChartCore.nowJ().slice(11); renderNew(); }
    catch (e) { $('nSt').textContent = '保存失敗：' + (e.code || e.message || e); } }, 600); }
function markNew(m) { const x = S.nsel; if (!x) return; const n = S.nnotes[nKey(x)] = S.nnotes[nKey(x)] || {}; n.mark = n.mark === m ? '' : m; renderNew(); saveNew(); }
$('nGood').onclick = () => markNew('good'); $('nLook').onclick = () => markNew('look');
$('nNote').oninput = () => { const x = S.nsel; if (!x) return; const n = S.nnotes[nKey(x)] = S.nnotes[nKey(x)] || {}; n.note = $('nNote').value; if (n.note && !n.mark) n.mark = 'look'; saveNew(); };
function drawNew(x, G) {
  const t = S.nsel; if (!t || !S.nr[S.sym] || !S.nr[S.sym].trades.includes(t)) return; const R = G.W - G.padR, Hb = G.H - G.padB;
  const ax = G.tx(t.t), bx = G.tx(t.xt), b2 = G.tx(t.xt2), ay = G.Y(t.e), up = t.s > 0, c = t.R > 0 ? '#34d399' : '#f87171';
  if (ax > -40 && ax < R + 40) { x.globalAlpha = 0.12; x.fillStyle = '#fbbf24'; x.fillRect(ax - Math.max(12, G.bw * 4), 0, Math.max(24, G.bw * 8), Hb); x.globalAlpha = 1; }
  x.lineWidth = 1.6; x.strokeStyle = '#fbbf24'; x.beginPath(); x.moveTo(ax - 30, ay); x.lineTo(Math.max(bx, ax + 60), ay); x.stroke();
  x.strokeStyle = '#f87171'; x.setLineDash([5, 4]); x.beginPath(); x.moveTo(ax - 30, G.Y(t.sl)); x.lineTo(ax + 90, G.Y(t.sl)); x.stroke();
  if (t.trail && t.trail.length) { x.strokeStyle = '#f87171'; x.setLineDash([3, 3]); x.lineWidth = 1.2; x.beginPath();
    t.trail.forEach((p, i) => { const x0 = G.tx(p[0]), x1 = G.tx(i + 1 < t.trail.length ? t.trail[i + 1][0] : t.xt), y = G.Y(p[1]); x.moveTo(x0, y); x.lineTo(x1, y); }); x.stroke(); x.lineWidth = 1.6; }
  if (t.swt) { const sx = G.tx(t.swt); x.strokeStyle = '#a78bfa'; x.setLineDash([4, 3]); x.beginPath(); x.moveTo(sx, 0); x.lineTo(sx, Hb); x.stroke(); x.setLineDash([]); x.font = '10px sans-serif'; x.fillStyle = '#a78bfa'; x.fillText('H1切替', sx + 3, 12); }
  x.strokeStyle = '#94a3b8'; x.setLineDash([2, 3]); x.beginPath(); x.moveTo(ax, ay); x.lineTo(b2, G.Y(t.x2)); x.stroke(); x.setLineDash([]);
  x.strokeStyle = c; x.lineWidth = 2; x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, G.Y(t.x)); x.stroke();
  x.fillStyle = c; x.beginPath(); x.arc(bx, G.Y(t.x), 4, 0, 7); x.fill(); x.fillStyle = '#94a3b8'; x.beginPath(); x.arc(b2, G.Y(t.x2), 3, 0, 7); x.fill();
  const sz = 10, yy = up ? ay + 5 : ay - 5; x.fillStyle = '#fbbf24'; x.beginPath();
  if (up) { x.moveTo(ax, yy); x.lineTo(ax - sz, yy + sz * 1.6); x.lineTo(ax + sz, yy + sz * 1.6); } else { x.moveTo(ax, yy); x.lineTo(ax - sz, yy - sz * 1.6); x.lineTo(ax + sz, yy - sz * 1.6); } x.fill();
  const lb = `${t.id} ${t.s > 0 ? '買' : '売'} ${t.R > 0 ? '+' : ''}${t.R}R`; x.font = 'bold 13px sans-serif'; const tw = x.measureText(lb).width + 12, ty = up ? Math.min(Hb - 24, yy + sz * 1.6 + 8) : Math.max(4, yy - sz * 1.6 - 30), tx0 = Math.min(R - tw - 2, Math.max(2, ax - tw / 2));
  x.fillStyle = '#fbbf24'; x.fillRect(tx0, ty, tw, 22); x.fillStyle = '#0a0f1a'; x.fillText(lb, tx0 + 6, ty + 16);
  x.font = '10px sans-serif'; x.fillStyle = '#f87171'; x.fillText('損切り', ax + 94, G.Y(t.sl) + 3); x.lineWidth = 1;
}
try { const t = localStorage.getItem('rvtf'); if (t && SPAN[t]) S.tf = t; } catch (e) {}
tfBtns(); loadSym(S.sym); loadDb();
