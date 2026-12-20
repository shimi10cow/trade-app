"""User's idea: a trend-side TL that price has closed through = correction, so skip entries until a new swing extreme (H4 Dow resumes).
Avoid mask: an H4 (or D1) trend-side TL was closed through within the last N bars AND price has not made a new H4 swing extreme since the break.
Compares precision with / without the avoid filter for a few entry rules.   python3 tl_avoid.py SYM"""
import sys, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
from sig_grid import H1, H4, D1, h4, c, tj, A, TRIG, ENV, win, sym
from hull_tl import multi_tl
import type_rules as TR      # B (base setups), lab, split, evaluate
n = len(c)
def broken_events(X, s, L=60):
    T = multi_tl(X, L, s, 3); cl = X.c.values; ev = np.zeros(len(X), bool)
    for t in range(1, len(X)):
        for v, k, o, j in T[t - 1]:
            # line value at bar t = v + k (per bar); closed through on bar t
            if s * (cl[t] - (v + k)) < 0: ev[t] = True; break
    return ev
def avoid_mask(X, s, hold_bars):
    ev = broken_events(X, s); hi = X.h.values if s > 0 else -X.l.values
    pos = np.searchsorted(X.index.values, H1.index.values, side='right') - 1
    last_ev = np.full(len(X), -10 ** 9); le = -10 ** 9; peak_since = np.full(len(X), np.nan); pk = np.nan
    for t in range(len(X)):
        if ev[t]: le = t; pk = -np.inf
        last_ev[t] = le
    out = np.zeros(n, bool); ext = H1.h.values if s > 0 else -H1.l.values
    for i, t in enumerate(pos):
        t0 = last_ev[t - 1] if t >= 1 else -10 ** 9       # breaks on closed bars only
        if t0 < 0 or t - t0 > hold_bars: continue
        # extreme before the break (the high that was made while the TL held) — new extreme after the break cancels avoidance
        prev_hi = hi[max(0, t0 - 20):t0 + 1].max(); after = max(hi[t0 + 1:t].max() if t > t0 + 1 else -np.inf, ext[i])
        out[i] = after <= prev_hi
    return out
AV = {s: dict(H4=avoid_mask(H4, s, 30), D1=avoid_mask(D1, s, 20)) for s in (1, -1)}
rules = {
    '強トレンド継続 (H1ブレイク・H4 MA差3超え・MA20順側)': lambda s: TRIG['H1 戻り高値(押し安値)ブレイク'](s) & (s * (h4.ma20.values - h4.ma75.values) / h4.atr.values > 3) & (s * (c - h4.ma20.values) > 0),
    'TL型 (H4/日足TLタッチ・MA差0.8〜2.8・MA20+0.2ATR・H1ブレイク)': lambda s: TRIG['H1 戻り高値(押し安値)ブレイク'](s) & (TR.B[s]['h4tl'] | TR.B[s]['d1tl'])
        & ((lambda g: (g >= .8) & (g <= 2.8))(s * (h4.ma20.values - h4.ma75.values) / h4.atr.values)) & (s * (c - h4.ma20.values) / h4.atr.values > .2),
    '水平反発型 (ロールリバーサル・H4ストキャス反転・MA20順側)': lambda s: TRIG['H4ストキャス 売られすぎから上向き'](s) & TR.B[s]['rr'] & (s * (c - h4.ma20.values) > 0),
    'H1ブレイク＋H4 MA20>75順（素の形）': lambda s: TRIG['H1 戻り高値(押し安値)ブレイク'](s) & (s * (h4.ma20.values - h4.ma75.values) > 0),
}
rows = []
for name, f in rules.items():
    for av in ('なし', 'H4 TL割れ後は回避', '日足 TL割れ後は回避', 'H4か日足のTL割れ後は回避'):
        def mk(s):
            m = f(s)
            if 'H4か' in av: m = m & ~AV[s]['H4'] & ~AV[s]['D1']
            elif 'H4' in av: m = m & ~AV[s]['H4']
            elif '日足' in av: m = m & ~AV[s]['D1']
            return m
        D = TR.evaluate(mk); p = lambda X: round(X.L.isin(['中', '直前']).mean() * 100) if len(X) else np.nan
        tr_, te_ = D[D.is_train], D[~D.is_train]
        rows.append(dict(ルール=name, 回避=av, 回数_年=round(len(D) / 4.9, 1), 精度_全体=p(D), 精度_22_24=p(tr_), 精度_25_26=p(te_),
                         エリアに入った数=D[D.L.isin(['中', '直前'])].shape[0], 外れた数=D[~D.L.isin(['中', '直前'])].shape[0]))
pd.set_option('display.width', 250); print(pd.DataFrame(rows).to_string(index=False))
