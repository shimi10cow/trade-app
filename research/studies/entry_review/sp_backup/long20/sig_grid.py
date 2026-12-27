"""New-EA entry definitions scored against the user's areas (no stop-loss yet: only WHERE they enter).
Environment (H4 / D1, closed bars) x timing trigger (H1 / H4 stochastic, H1 MA20 reclaim, H1 swing break). One signal per side per 12h.
Score: area hit rate (all areas / the areas no EA entered), share of signals inside a same-direction area, too-late share, signals per year,
and a no-stop quality check (3-day move in the trade direction vs against, in H4 ATR).   python3 sig_grid.py SYM"""
import sys, itertools, pandas as pd, numpy as np
from rvlib import bars, areas, trades, server_to_jst_min
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
m = bars(sym); agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
def prep(X, k=2):
    X = X.copy()
    for n in (20, 75, 200): X[f'ma{n}'] = X.c.rolling(n).mean()
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))); X['atr'] = tr.rolling(14).mean()
    sh = X.h == X.h.rolling(2 * k + 1, center=True).max(); sl = X.l == X.l.rolling(2 * k + 1, center=True).min()
    X['swh'] = X.h.where(sh).shift(k).ffill(); X['swl'] = X.l.where(sl).shift(k).ffill()
    X['swh2'] = X.h.where(sh).dropna().shift(1).reindex(X.index).shift(k).ffill(); X['swl2'] = X.l.where(sl).dropna().shift(1).reindex(X.index).shift(k).ffill()
    X['swl_t'] = pd.Series(X.index, index=X.index).where(sl).shift(k).ffill(); X['swh_t'] = pd.Series(X.index, index=X.index).where(sh).shift(k).ffill()
    X['swl2_t'] = X.swl_t.where(sl.shift(k, fill_value=False)).dropna().shift(1).reindex(X.index).ffill()
    X['swh2_t'] = X.swh_t.where(sh.shift(k, fill_value=False)).dropna().shift(1).reindex(X.index).ffill()
    lo14, hi14 = X.l.rolling(14).min(), X.h.rolling(14).max(); X['K'] = (100 * (X.c - lo14) / (hi14 - lo14)).rolling(3).mean(); X['D'] = X.K.rolling(3).mean()
    X['dow'] = np.where((X.swh > X.swh2) & (X.swl > X.swl2), 1, np.where((X.swh < X.swh2) & (X.swl < X.swl2), -1, 0))
    return X
H1, H4, D1 = (prep(m.resample(r).agg(agg).dropna()) for r in ('1h', '4h', '1D'))
# H4 state seen at each H1 bar close (last CLOSED H4 / D1 bar)
def asof(X, dur):
    Y = X.copy(); Y.index = Y.index + dur; return Y.reindex(H1.index + pd.Timedelta(hours=1), method='ffill')
h4 = asof(H4, pd.Timedelta(hours=4)); d1 = asof(D1, pd.Timedelta(days=1)); c = H1.c.values
# automatic H4 trend-side trendline through the last two H4 swing lows (buy) / highs (sell), price at this H1 close
def tl(lo_t, lo, lo2_t, lo2):
    dt = (lo_t - lo2_t).dt.total_seconds().values; k = (lo.values - lo2.values) / np.where(dt == 0, np.nan, dt)
    t = (H1.index + pd.Timedelta(hours=1) - lo_t).dt.total_seconds().values if hasattr(lo_t, 'dt') else 0
    return lo.values + k * t, k
tlb, kb = tl(h4.swl_t, h4.swl, h4.swl2_t, h4.swl2); tls, ks = tl(h4.swh_t, h4.swh, h4.swh2_t, h4.swh2)
# H4 horizontal levels: previous H4 swing highs / lows of the last 60 H4 bars (role reversal): nearest level beyond / at price
lvl_hi = H4.h.where(H4.h == H4.h.rolling(5, center=True).max()); lvl_lo = H4.l.where(H4.l == H4.l.rolling(5, center=True).min())
levels = pd.concat([lvl_hi, lvl_lo]).dropna().sort_index()
lv_t = (levels.index + pd.Timedelta(hours=12)).values; lv_p = levels.values           # known 2 H4 bars later
def near_level(i, s, atr):
    t = H1.index[i] + pd.Timedelta(hours=1); j = np.searchsorted(lv_t, t.to_datetime64()); k0 = np.searchsorted(lv_t, (t - pd.Timedelta(days=40)).to_datetime64())
    P = lv_p[k0:j]
    if not len(P): return False
    lo_ = H1.l.values[max(0, i - 6):i + 1].min() if s > 0 else H1.h.values[max(0, i - 6):i + 1].max()
    return bool(np.any(np.abs(P - lo_) <= 0.3 * atr) and (s * (c[i] - P[np.argmin(np.abs(P - lo_))]) > 0))
K1, D1k, K4, D4 = H1.K.values, H1.D.values, h4.K.values, h4.D.values
NL = {sd: np.array([near_level(i, sd, h4.atr.values[i]) if h4.atr.values[i] == h4.atr.values[i] else False for i in range(len(c))]) for sd in (1, -1)}
ENV = {
    'H4ダウ順': lambda s: (s * h4.dow.values) > 0,
    'H4 MA20>75順': lambda s: s * (h4.ma20.values - h4.ma75.values) > 0,
    '日足MA20>75順': lambda s: s * (d1.ma20.values - d1.ma75.values) > 0,
    'H4直近スイング更新(10本内)': lambda s: (pd.Series(s * (h4.c.values - (h4.swh.values if s > 0 else h4.swl.values)) > 0).rolling(40, min_periods=1).max().values > 0),
    'H4押し目明け(直近8本でH4ストキャス<30)': lambda s: (pd.Series((K4 < 30) if s > 0 else (K4 > 70)).rolling(32, min_periods=1).max().values > 0),
    'H4水平線付近(安値/高値が0.3ATR内で反発)': lambda s: NL[s],
    'H4自動推進TLの上(1ATR内)': lambda s: ((kb > 0) & (c - tlb >= -0.2 * h4.atr.values) & (c - tlb <= 1.0 * h4.atr.values)) if s > 0 else ((ks < 0) & (tls - c >= -0.2 * h4.atr.values) & (tls - c <= 1.0 * h4.atr.values)),
}
TRIG = {
    'H1ストキャス 売られすぎから上向き': lambda s: (s > 0) & (np.roll(K1, 1) < 25) & (K1 > D1k) & (np.roll(K1, 1) <= np.roll(D1k, 1)) | (s < 0) & (np.roll(K1, 1) > 75) & (K1 < D1k) & (np.roll(K1, 1) >= np.roll(D1k, 1)),
    'H4ストキャス 売られすぎから上向き': lambda s: (s > 0) & (np.roll(K4, 1) < 30) & (K4 > D4) & (np.roll(K4, 1) <= np.roll(D4, 1)) | (s < 0) & (np.roll(K4, 1) > 70) & (K4 < D4) & (np.roll(K4, 1) >= np.roll(D4, 1)),
    'H1 MA20を取り戻す': lambda s: (s * (c - H1.ma20.values) > 0) & (s * (np.roll(c, 1) - np.roll(H1.ma20.values, 1)) <= 0),
    'H1 戻り高値(押し安値)ブレイク': lambda s: (s * (c - (H1.swh.values if s > 0 else H1.swl.values)) > 0) & (s * (np.roll(c, 1) - (np.roll(H1.swh.values, 1) if s > 0 else np.roll(H1.swl.values, 1))) <= 0),
}
A = areas(sym); tj = server_to_jst_min(H1.index + pd.Timedelta(hours=1)); t0, t1 = A[0]['a'] - 2880, max(a['b'] for a in A) + 14 * 1440
win = (tj >= t0) & (tj <= t1)
T = trades(sym); missed = [a for a in A if not ((T.side == a['s']) & (T.tj >= a['a'] - 2880) & (T.tj <= a['b'] + 1440)).any()]
fwd_hi = pd.Series(H1.h.values[::-1]).rolling(72, min_periods=1).max().values[::-1]; fwd_lo = pd.Series(H1.l.values[::-1]).rolling(72, min_periods=1).min().values[::-1]
atr4 = h4.atr.values
def score(mask_b, mask_s):
    sig = []
    for s, mk in ((1, mask_b), (-1, mask_s)):
        idx = np.where(mk & win)[0]; last = -10 ** 9
        for i in idx:
            if tj[i] - last >= 12 * 60 and i + 1 < len(c): sig.append((i, s)); last = tj[i]
    if not sig: return None
    hit = set(); pos = []
    for i, s in sig:
        t = tj[i]; p = '無関係'
        for a in A:
            if a['s'] == s and a['a'] <= t <= a['b']: p = '中'; hit.add(id(a)); break
        else:
            if any(a['s'] != s and a['a'] <= t <= a['b'] for a in A): p = '逆'
            else:
                ha = min([(t - a['b']) / 60 for a in A if a['s'] == s and t > a['b']] or [1e9]); hb = min([(a['a'] - t) / 60 for a in A if a['s'] == s and t < a['a']] or [1e9])
                p = '直前' if hb <= 48 and hb < ha else '遅すぎ' if 72 < ha <= 336 else '直後' if ha <= 72 else '無関係'
        fav = ((fwd_hi[i + 1] - c[i]) if s > 0 else (c[i] - fwd_lo[i + 1])) / atr4[i]; adv = ((c[i] - fwd_lo[i + 1]) if s > 0 else (fwd_hi[i + 1] - c[i])) / atr4[i]
        pos.append((p, fav, adv))
    P = pd.DataFrame(pos, columns=['p', 'fav', 'adv']); n = len(P); yrs = (t1 - t0) / 525600
    typ = {}
    for a in A: typ.setdefault(a['typ'], [0, 0]); typ[a['typ']][1] += 1; typ[a['typ']][0] += id(a) in hit
    return {'種類別的中': ' '.join(f"{k[:6]}{v[0]}/{v[1]}" for k, v in typ.items()), '回数/年': round(n / yrs, 1), '中%': round((P.p == '中').mean() * 100), '直前%': round((P.p == '直前').mean() * 100), '遅すぎ%': round((P.p == '遅すぎ').mean() * 100),
            '逆%': round((P.p == '逆').mean() * 100), 'エリア的中%': round(len(hit) / len(A) * 100), '取りこぼし的中': f"{sum(id(a) in hit for a in missed)}/{len(missed)}",
            '3日 順/逆(ATR)': f"{P.fav.median():.1f}/{P.adv.median():.1f}", '順>逆の割合%': round((P.fav > P.adv).mean() * 100)}
if __name__ == '__main__':
    rows = []
    base_b = np.ones(len(c), bool)
    for trig in TRIG:
        for r in range(0, 3):
            for envs in itertools.combinations(ENV, r):
                mb = TRIG[trig](1).copy(); ms = TRIG[trig](-1).copy()
                for e in envs: mb &= ENV[e](1); ms &= ENV[e](-1)
                sc = score(mb, ms)
                if sc: rows.append({'タイミング': trig, '環境': '・'.join(envs) or '（なし）', **sc})
    R = pd.DataFrame(rows); pd.set_option('display.width', 300); pd.set_option('display.max_rows', 500)
    R.to_pickle(f'{sym}_siggrid.pkl')
    print(f'{sym}: areas {len(A)}, missed by every EA {len(missed)}; time inside a same-direction area (random signal baseline): ', end='')
    inside = np.zeros(len(c), bool)
    for a in A: inside |= (tj >= a['a']) & (tj <= a['b'])
    print(f"{inside[win].mean() * 100 / 2:.0f}% (half: random side)")
    R['score'] = R['中%'] * R['エリア的中%'] / 100
    print(R[R['回数/年'] <= 80].sort_values('score', ascending=False).head(30).drop(columns='score').to_string(index=False))
