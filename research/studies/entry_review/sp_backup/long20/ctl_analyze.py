"""Which ENVIRONMENT makes a correction-TL break land in the user's area?  (timing fixed = M15 correction-TL break)
1) each feature: precision by quartile, per pair (a feature counts only if the direction agrees on both pairs)
2) rule search: 1-3 conditions (feature >= / <= a quartile cut), found on one pair, checked on the other (both ways).
Signals deduped to one per side per 12h AFTER the conditions.   python3 ctl_analyze.py [H1|M15]"""
import sys, itertools, numpy as np, pandas as pd
tf = sys.argv[1] if len(sys.argv) > 1 else 'M15'
E = pd.concat([pd.read_pickle(f'{s}_ctl.pkl') for s in ('EURUSD', 'GBPUSD')]); E = E[(E.tf == tf) & E.in_win].reset_index(drop=True)
FE = ['日足MA差', '日足MA20との位置', '日足ダウ', 'H4MA差', 'H4MA20との位置', 'H4MA75との位置', 'H4ダウ', 'H1MA差', 'H1MA75との位置', 'H1ダウ',
      '推進の大きさ_H4ATR', '押しの深さ', '押しの長さ_時間', '押しがH4MA20に届いた', '押しがH4MA75に届いた', '押しで推進TLタッチ', '押しでH4水平線タッチ',
      'TL割れ後', 'H4ストキャス', 'H4レンジ内位置']
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
yrs = 4.95
def dedup(X):
    keep = []; last = {}
    for r in X.sort_values('tj').itertuples():
        k = (r.sym, r.s)
        if r.tj - last.get(k, -1e18) >= 720: keep.append(r.Index); last[k] = r.tj
    return X.loc[keep]
base = {s: dedup(E[E.sym == s]).ok.mean() * 100 for s in ('EURUSD', 'GBPUSD')}
print(f'{tf} 調整TLブレイク: 条件なしの精度 EURUSD {base["EURUSD"]:.0f}% / GBPUSD {base["GBPUSD"]:.0f}%\n')
print('1) 特徴ごと: 4分位の精度%（EURUSD | GBPUSD）')
cuts = {}
for f in FE:
    v = E[f]; uniq = v.dropna().unique()
    if len(uniq) <= 3:
        q = v; labs = sorted(uniq)
    else:
        qs = v.quantile([.25, .5, .75]).values; cuts[f] = qs; q = np.digitize(v, qs); labs = range(4)
    txt = []
    for s in ('EURUSD', 'GBPUSD'):
        m = E.sym == s; txt.append(' '.join(f'{(E.ok[m & (q == l)]).mean() * 100:3.0f}' for l in labs))
    rng = '' if len(uniq) <= 3 else '  境目 ' + ' / '.join(f'{x:.2f}' for x in cuts[f])
    print(f'  {f:14s} {txt[0]} | {txt[1]}{rng}' + ('  （値: ' + ','.join(str(x) for x in labs) + '）' if len(uniq) <= 3 else ''))
# 2) rule search
conds = []
for f in FE:
    uniq = E[f].dropna().unique()
    if len(uniq) <= 3:
        for u in uniq: conds.append((f'{f}={u:g}', lambda X, f=f, u=u: X[f] == u))
    else:
        for qv in cuts[f]:
            conds.append((f'{f}>={qv:.2f}', lambda X, f=f, qv=qv: X[f] >= qv)); conds.append((f'{f}<{qv:.2f}', lambda X, f=f, qv=qv: X[f] < qv))
E = E.sort_values('tj').reset_index(drop=True)
grp = {k: np.where(((E.sym == k[0]) & (E.s == k[1])).values)[0] for k in itertools.product(('EURUSD', 'GBPUSD'), (1, -1))}
TJ = E.tj.values; OK = E.ok.values; AID = E.aid.values
def score_mask(m):
    row = {}
    for sy in ('EURUSD', 'GBPUSD'):
        idx = []
        for sd in (1, -1):
            last = -1e18
            for i in grp[(sy, sd)][m[grp[(sy, sd)]]]:
                if TJ[i] - last >= 720: idx.append(i); last = TJ[i]
        if len(idx) < 25: return None
        idx = np.array(idx); row[f'{sy}_回/年'] = round(len(idx) / yrs, 1); row[f'{sy}_精度'] = round(OK[idx].mean() * 100)
        row[f'{sy}_拾ったエリア'] = len(set(AID[idx][OK[idx]]))
    return row
M = {c[0]: c[1](E).values for c in conds}
fname = lambda c: c.split('>=')[0].split('<')[0].split('=')[0]
def run(combos):
    out = []
    for cs in combos:
        if len({fname(c) for c in cs}) < len(cs): continue
        m = np.logical_and.reduce([M[c] for c in cs])
        if m.sum() < 60: continue
        r = score_mask(m)
        if r: r['条件'] = ' & '.join(cs); r['_cs'] = cs; r['低い方'] = min(r['EURUSD_精度'], r['GBPUSD_精度']); out.append(r)
    return out
r1 = run([(c,) for c in M]); top1 = [r['_cs'] for r in sorted(r1, key=lambda r: -r['低い方'])[:25]]
r2 = run(sorted({tuple(sorted(t + (c,))) for t in top1 for c in M})); top2 = [r['_cs'] for r in sorted(r2, key=lambda r: -r['低い方'])[:30]]
r3 = run(sorted({tuple(sorted(t + (c,))) for t in top2 for c in M}))
res = r1 + r2 + r3
R = pd.DataFrame(res).drop(columns='_cs').drop_duplicates('条件')
R.to_pickle(f'ctl_rules_{tf}.pkl')
print('\n2) 両通貨で精度が高い条件（低い方の精度で並べる、各通貨25回以上）')
for k in (1, 2, 3):
    X = R[R.条件.str.count('&') == k - 1].sort_values('低い方', ascending=False).head(8)
    print(f'\n  条件{k}つ'); print(X[['条件', 'EURUSD_回/年', 'EURUSD_精度', 'EURUSD_拾ったエリア', 'GBPUSD_回/年', 'GBPUSD_精度', 'GBPUSD_拾ったエリア']].to_string(index=False))
