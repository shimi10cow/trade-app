import json, pandas as pd, numpy as np
d = json.load(open('dbdump/areas/EURUSD-2022.json')); o = d.get('data', d)['objs']
J = lambda m: pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=m)
A = []
for x in o:
    if x['type'] not in ('eb', 'es'): continue
    t2, p2 = x.get('t2', x['t1']), x.get('p2', x['p1'])
    A.append(dict(side=1 if x['type'] == 'eb' else -1, a=J(min(x['t1'], t2)), b=J(max(x['t1'], t2)), lo=min(x['p1'], p2), hi=max(x['p1'], p2), why='・'.join(x.get('why', []))))
A = pd.DataFrame(A).sort_values('a').reset_index(drop=True)
T = pd.read_pickle('eu22/trades.pkl'); T = T[(T.t >= '2022-01-01') & (T.t < '2023-01-01')].copy()
T['tj'] = T.t + pd.to_timedelta(np.where(T.t.dt.month.between(4, 10), 6, 7), unit='h')   # XM server -> JST (approx.)
def where(r):
    for i, a in A.iterrows():
        if a.a <= r.tj <= a.b:
            inp = a.lo <= r.entry <= a.hi
            return i, ('同方向' if r.side == a.side else '逆方向') + ('・枠内' if inp else '・時間内だけ')
    return -1, 'エリア外'
T[['area', 'kind']] = T.apply(lambda r: pd.Series(where(r)), axis=1)
print('EA trades 2022:', len(T), ' total R', round(T.R.sum(), 1))
print(T.groupby('kind').R.agg(['count', 'sum', 'mean']).round(2))
print('\nby area')
for i, a in A.iterrows():
    x = T[T.area == i]; same = x[x.kind.str.startswith('同方向')]
    print(f"{i:2d} {'買' if a.side > 0 else '売'} {a.a:%m-%d}〜{a.b:%m-%d} {(a.b - a.a).total_seconds() / 3600:5.0f}h {round((a.hi - a.lo) * 1e4):4d}pip  同方向{len(same)}件 {same.R.sum():+.1f}R  逆{len(x) - len(same)}件  EA:{','.join(sorted(set(k.split('@')[0] for k in same.key)))}  {a.why}")
out = T[T.kind == 'エリア外']
print('\noutside areas by side:', out.groupby('side').R.agg(['count', 'sum']).round(1).to_dict())
print('\nby EA (same-dir inside vs outside)')
T['in'] = T.kind.str.startswith('同方向')
print(T.groupby(['key', 'in']).R.agg(['count', 'sum']).round(1).unstack().fillna(0))
