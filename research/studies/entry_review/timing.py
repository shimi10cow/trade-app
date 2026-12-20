"""Where do the existing EAs enter relative to each area (by area type)?  早い(<=48h before) / 中(inside, % of the way) / 遅い(<=48h after) / 無し."""
import sys, json, glob, pandas as pd, numpy as np; sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live.report import server_to_jst_min
sym = sys.argv[1] if len(sys.argv) > 1 else 'EURUSD'
T = pd.read_pickle('eu5/trades.pkl'); T = T[T.R == T.R].reset_index(drop=True); T['tj'] = server_to_jst_min(T.t)
auto = json.load(open(f'review/data/auto_{sym}.json'))
A = []
for f in glob.glob(f'dbdump/areas/{sym}-*.json'):
    o = json.load(open(f)); o = o.get('data', o)['objs']
    for x in o:
        if x['type'] in ('eb', 'es'):
            t2 = x.get('t2', x['t1']); A.append(dict(id=x['id'], s=1 if x['type'] == 'eb' else -1, a=min(x['t1'], t2), b=max(x['t1'], t2),
                                                     lo=min(x['p1'], x.get('p2', x['p1'])), hi=max(x['p1'], x.get('p2', x['p1'])), typ=auto.get(x['id'], {}).get('type', '?')))
A = sorted(A, key=lambda a: a['a']); H = 48 * 60; rows = []
for a in A:
    x = T[(T.side == a['s']) & (T.tj >= a['a'] - H) & (T.tj <= a['b'] + H)].sort_values('tj')
    pos = []
    for r in x.itertuples():
        p = 'early' if r.tj < a['a'] else ('late' if r.tj > a['b'] else 'in')
        pos.append((p, (r.tj - a['a']) / max(60, a['b'] - a['a']), r.key.split('@')[0], r.R))
    first = pos[0] if pos else None
    rows.append(dict(start=str(pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=a['a']))[:10], side='買' if a['s'] > 0 else '売', typ=a['typ'], h=round((a['b'] - a['a']) / 60),
                     first=('無し' if not first else {'early': '早い', 'in': f"中{first[1] * 100:.0f}%", 'late': '遅い'}[first[0]] + f" {first[2]} {first[3]:+.1f}R"),
                     n_in=sum(p[0] == 'in' for p in pos), R_in=round(sum(p[3] for p in pos if p[0] == 'in'), 1),
                     n_early=sum(p[0] == 'early' for p in pos), R_early=round(sum(p[3] for p in pos if p[0] == 'early'), 1),
                     cat=('無し' if not pos else ('早い' if first[0] == 'early' else ('前半' if first[0] == 'in' and first[1] < 0.5 else ('後半' if first[0] == 'in' else '遅い'))))))
R = pd.DataFrame(rows); pd.set_option('display.width', 250)
print(R.to_string(index=False))
print('\nfirst EA entry vs area, by type'); print(pd.crosstab(R.typ, R.cat, margins=True).to_string())
print('\nall:', R.cat.value_counts().to_dict(), ' inside: n', R.n_in.sum(), 'R', R.R_in.sum().round(1), ' early: n', R.n_early.sum(), 'R', R.R_early.sum().round(1))
