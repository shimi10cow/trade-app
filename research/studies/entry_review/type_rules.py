"""Per area type: a base setup that matches the type + timing + 1-2 extra conditions; keep rules with HIGH PRECISION (share of signals inside / just before
a same-direction area), not coverage.  Rules are found on 2022-2024 and checked on 2025-2026.   python3 type_rules.py SYM"""
import sys, os, itertools, pickle, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
from sig_grid import H1, H4, D1, h4, d1, c, tj, A, TRIG, win, sym
from hull_tl import multi_tl
pd.set_option('display.width', 300); pd.set_option('display.max_rows', 300)
n = len(c); at4 = h4.atr.values
pos4 = np.searchsorted(H4.index.values, H1.index.values, side='right') - 1      # forming H4 bar for each H1 bar
posD = np.searchsorted(D1.index.values, H1.index.values, side='right') - 1
def within(mask, hrs): return pd.Series(mask).rolling(hrs, min_periods=1).max().values > 0
# ---------- base setups (per side) ----------
cache = f'{sym}_typebase.pkl'
if os.path.exists(cache): B = pickle.load(open(cache, 'rb'))
else:
    B = {}
    for s in (1, -1):
        ext = H1.l.values if s > 0 else H1.h.values
        # trendline touch: H1 low (high) within 0.3 ATR of an unbroken trend-side TL while the close stays on the right side
        def tl_touch(X, pos, L):
            T = multi_tl(X, L, s, 3); atx = X.atr.values; out = np.zeros(n, bool)
            for i, t in enumerate(pos):
                if t < 0: continue
                for v, k, o, j in T[t]:
                    if s * (ext[i] - v) <= 0.3 * atx[t] and s * (c[i] - v) > 0: out[i] = True; break
            return out
        # horizontal level touch: H4 pivot (3 bars) highs/lows of the last 60 days, known 3 bars after; role reversal = old high now support (buy)
        hi, lo = H4.h.values, H4.l.values; piv = 3; lv = []
        for i in range(piv, len(H4) - piv):
            if hi[i] >= hi[i - piv:i + piv + 1].max(): lv.append((i + piv, hi[i], +1))
            if lo[i] <= lo[i - piv:i + piv + 1].min(): lv.append((i + piv, lo[i], -1))
        lv = sorted(lv); lt = np.array([x[0] for x in lv]); lp = np.array([x[1] for x in lv]); lk = np.array([x[2] for x in lv])
        rr = np.zeros(n, bool); sr = np.zeros(n, bool)
        for i, t in enumerate(pos4):
            if t < 1: continue
            j1 = np.searchsorted(lt, t); j0 = np.searchsorted(lt, t - 360)
            P, K = lp[j0:j1], lk[j0:j1]
            if not len(P): continue
            near = (np.abs(ext[i] - P) <= 0.3 * at4[i]) & (s * (c[i] - P) > 0)
            rr[i] = np.any(near & (K == s)); sr[i] = np.any(near & (K == -s))     # buy: old HIGH retested from above = role reversal
        # H4 breakout: H4 close beyond the 30-bar extreme (closed bar), within the last 8 H4 bars
        Hc = H4.c.values; brk4 = np.zeros(len(H4), bool)
        prev = (pd.Series(hi).rolling(30).max().shift(1) if s > 0 else pd.Series(lo).rolling(30).min().shift(1)).values
        brk4 = s * (Hc - prev) > 0
        brk = np.array([t >= 1 and brk4[max(0, t - 9):t].any() for t in pos4])
        B[s] = dict(h4tl=within(tl_touch(H4, pos4, 60), 6), d1tl=within(tl_touch(D1, posD, 60), 24), rr=within(rr, 6), sr=within(sr, 6), brk=brk)
    pickle.dump(B, open(cache, 'wb'))
# ---------- features for extra conditions ----------
def feats(s):
    g = s * (h4.ma20.values - h4.ma75.values) / at4
    return {'H4 MA20>75 差0.5〜3': (g >= 0.5) & (g <= 3), 'H4 MA差 3超え': g > 3, 'H4 MA20の順側': s * (c - h4.ma20.values) > 0,
            'H4 MA20から1ATR以内': np.abs(c - h4.ma20.values) / at4 <= 1, 'H4ダウ順': s * h4.dow.values > 0, '日足MA20>75順': s * (d1.ma20.values - d1.ma75.values) > 0,
            '日足MA20>75逆': s * (d1.ma20.values - d1.ma75.values) < 0,
            'H4ストキャス押し(<40)直近': within((h4.K.values < 40) if s > 0 else (h4.K.values > 60), 24), 'H4ストキャス30〜70': (h4.K.values > 30) & (h4.K.values < 70),
            '日足ストキャス押し(<40)': (d1.K.values < 40) if s > 0 else (d1.K.values > 60)}
TYPES = {'H4 推進TL反発': 'h4tl', '日足 推進TL反発': 'd1tl', 'H4 水平反発(ロールリバーサル)': 'rr', 'H4 水平反発(同じ役割)': 'sr', 'H4 水平ブレイク': 'brk'}
# ---------- labels for every H1 bar ----------
lab = {}
for s in (1, -1):
    L = np.full(n, '外', dtype=object); ty = np.full(n, '', dtype=object)
    for a in A:
        if a['s'] != s: continue
        m_in = (tj >= a['a']) & (tj <= a['b']); m_pre = (tj >= a['a'] - 2880) & (tj < a['a'])
        L[m_pre & (L == '外')] = '直前'; L[m_in] = '中'; ty[m_in | m_pre] = a['typ']
    lab[s] = (L, ty)
split = tj < (pd.Timestamp('2025-01-01') - pd.Timestamp('1970-01-01')).total_seconds() / 60 + 540
def evaluate(mk_fn):
    rows = []
    for s in (1, -1):
        mk = mk_fn(s) & win; last = -10 ** 9
        for i in np.where(mk)[0]:
            if tj[i] - last >= 12 * 60: rows.append((i, s, lab[s][0][i], lab[s][1][i], split[i])); last = tj[i]
    return pd.DataFrame(rows, columns=['i', 's', 'L', 'typ', 'is_train'])
yrs_tr = (min(tj[~split & win].min(), tj[win].max()) - tj[win].min()) / 525600; yrs_te = (tj[win].max() - tj[~split & win].min()) / 525600
base_rate = {}
if __name__ == '__main__':
    out = []
    TR = {'H1ブレイク': 'H1 戻り高値(押し安値)ブレイク', 'H1 MA20取り戻し': 'H1 MA20を取り戻す', 'H1ストキャス': 'H1ストキャス 売られすぎから上向き', 'H4ストキャス': 'H4ストキャス 売られすぎから上向き'}
    for tname, key in TYPES.items():
        for trn, trk in TR.items():
            F = {s: feats(s) for s in (1, -1)}
            for r in range(0, 3):
                for ex in itertools.combinations(F[1].keys(), r):
                    if 'H4 MA20>75 差0.5〜3' in ex and 'H4 MA差 3超え' in ex or '日足MA20>75順' in ex and '日足MA20>75逆' in ex: continue
                    D = evaluate(lambda s: B[s][key] & TRIG[trk](s) & np.logical_and.reduce([F[s][e] for e in ex] + [np.ones(n, bool)]))
                    if len(D) < 10: continue
                    tr_, te_ = D[D.is_train], D[~D.is_train]
                    p = lambda X: round(X.L.isin(['中', '直前']).mean() * 100) if len(X) else np.nan
                    out.append(dict(型=tname, タイミング=trn, 追加条件='・'.join(ex) or '（なし）', 回数_年=round(len(tr_) / yrs_tr, 1), 精度_学習=p(tr_), 回数_検証=len(te_), 精度_検証=p(te_),
                                    同じ型のエリアに入った割合=round((D[D.L.isin(['中', '直前'])].typ == tname.split('(')[0].replace('(ロールリバーサル)', '').strip()).mean() * 100) if D.L.isin(['中', '直前']).any() else 0))
if __name__ == '__main__':
  R = pd.DataFrame(out); R.to_pickle(f'{sym}_typerules.pkl')
  print(f'{sym}: 学習 2022-2024 ({yrs_tr:.1f}年) / 検証 2025-2026 ({yrs_te:.1f}年)')
  for tname in TYPES:
      X = R[(R.型 == tname) & (R.回数_年 >= 3)].sort_values('精度_学習', ascending=False)
      base = R[(R.型 == tname) & (R.追加条件 == '（なし）')]
      print(f'\n■ {tname}  （条件なしの精度: ' + ' / '.join(f"{b.タイミング} {b.精度_学習}%" for b in base.itertuples()) + '）')
      print(X.head(8).drop(columns='型').to_string(index=False))
