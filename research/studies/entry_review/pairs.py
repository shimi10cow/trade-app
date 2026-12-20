"""Pair review: out-of-area entries that look the same as in-area entries by the current features.
Entry = B / M15 stoch / P2 / X3 (ctl_entry.py).  Features from the M15 correction-break event of the same correction (ctl_events.py).
OUT = losing entry, no area of either side within 2 days.  IN = winning in-area entry; nearest neighbour on the standardised features.
Writes review/data/pairs_SYM.json for the review page.  python3 pairs.py"""
import json, numpy as np, pandas as pd
from rvlib import areas, bars, server_to_jst_min
F = ['日足MA20との位置', '日足MA差', 'H4MA75との位置', 'H4MA20との位置', 'H4ダウ', '日足ダウ', '推進の大きさ_H4ATR', '押しの深さ', '押しの長さ_時間', 'H4ストキャス']
N_PER = 7
for sym in ('EURUSD', 'GBPUSD'):
    A = areas(sym); a0 = min(a['a'] for a in A); b0 = max(a['b'] for a in A)
    T = pd.read_pickle(f'{sym}_entry_trades.pkl').query("env=='B' and trig=='E2' and stop=='P2' and exit=='X3'").reset_index(drop=True)
    T['tj'] = server_to_jst_min(pd.DatetimeIndex(T.te)); T = T[(T.tj >= a0) & (T.tj <= b0)].reset_index(drop=True)
    T['ok'] = [any(a['s'] == s and a['a'] - 2880 <= t <= a['b'] for a in A) for s, t in zip(T.s, T.tj)]
    T['far'] = [not any(a['a'] - 2880 <= t <= a['b'] + 2880 for a in A) for t in T.tj]
    E = pd.read_pickle(f'{sym}_ctl.pkl').query("tf=='M15'")
    rows = []
    for r in T.itertuples():                                   # same correction: next break of the same side within 2 days, else the last one within 1 day
        e = E[(E.s == r.s) & (E.te >= r.te) & (E.te <= r.te + pd.Timedelta(days=2))]
        if not len(e): e = E[(E.s == r.s) & (E.te < r.te) & (E.te >= r.te - pd.Timedelta(days=1))].iloc[::-1]
        rows.append(e.iloc[0][F] if len(e) else pd.Series(np.nan, index=F))
    X = pd.concat([T, pd.DataFrame(rows).reset_index(drop=True)], axis=1).dropna(subset=['押しの深さ', 'H4MA75との位置'])
    Z = X[F].astype(float); Z = (Z - Z.mean()) / Z.std(); Z = Z.fillna(0)
    m = bars(sym); C = m.c.reindex(pd.DatetimeIndex(X.te) - pd.Timedelta(minutes=15), method='ffill').values
    X['e'] = C; X['sl'] = X.e - X.s * X.risk / 1e4
    OUT = X[(~X.ok) & X.far & (X.R <= 0)]; IN = X[X.ok & (X.R > 0)]
    cand = []
    for i in OUT.index:
        same = IN[IN.s == X.s[i]]; pool = same if len(same) else IN
        d = np.sqrt(((Z.loc[pool.index] - Z.loc[i]) ** 2).sum(axis=1)); j = d.idxmin(); cand.append((d[j], i, j))
    cand.sort(); used_in, used_yr, pick = set(), {}, []
    for d, i, j in cand:                                       # closest pairs, each IN once, at most 2 per year
        y = X.te[i].year
        if j in used_in or used_yr.get(y, 0) >= 2: continue
        used_in.add(j); used_yr[y] = used_yr.get(y, 0) + 1; pick.append((d, i, j))
        if len(pick) == N_PER: break
    def side(k):
        r = X.loc[k]; return dict(t=int(r.tj), s=int(r.s), e=round(float(r.e), 5), sl=round(float(r.sl), 5), R=round(float(r.R), 2), pips=round(float(r.risk), 1),
                                  f={c: (None if pd.isna(r[c]) else round(float(r[c]), 2)) for c in F})
    out = [dict(id=f'{sym}-P{n + 1}', d=round(float(d), 2), out=side(i), inn=side(j)) for n, (d, i, j) in enumerate(sorted(pick, key=lambda p: X.te[p[1]]))]
    json.dump({'feat': F, 'pairs': out}, open(f'review/data/pairs_{sym}.json', 'w'), ensure_ascii=False)
    print(sym, 'trades', len(X), 'OUT', len(OUT), 'IN', len(IN), 'picked', len(out))
    for p in out: print(' ', p['id'], 'dist', p['d'], 'OUT', pd.Timestamp(p['out']['t'], unit='m'), p['out']['R'], '| IN', pd.Timestamp(p['inn']['t'], unit='m'), p['inn']['R'])
