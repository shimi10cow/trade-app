"""Trades NOT inside a same-direction area: how long after the end of the last same-direction area (or before the next one), or unrelated."""
import sys, json, glob, pandas as pd; sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live.report import server_to_jst_min
T = pd.read_pickle('eu5/trades.pkl'); T = T[T.R == T.R].reset_index(drop=True); T['tj'] = server_to_jst_min(T.t)
A = []
for f in glob.glob('dbdump/areas/EURUSD-*.json'):
    o = json.load(open(f)); o = o.get('data', o)['objs']
    for x in o:
        if x['type'] in ('eb', 'es'):
            t2 = x.get('t2', x['t1']); A.append(dict(s=1 if x['type'] == 'eb' else -1, a=min(x['t1'], t2), b=max(x['t1'], t2), lo=min(x['p1'], x.get('p2', x['p1'])), hi=max(x['p1'], x.get('p2', x['p1']))))
lo, hi = min(a['a'] for a in A) - 2880, max(a['b'] for a in A) + 2880
T = T[(T.tj >= lo) & (T.tj <= hi)].copy()
def cls(r):
    same = [a for a in A if a['s'] == r.side]
    if any(a['a'] <= r.tj <= a['b'] for a in same): return 'エリアの中', None
    if any(a['a'] <= r.tj <= a['b'] for a in A): return '逆方向のエリアの中', None
    after = [(r.tj - a['b']) / 60 for a in same if r.tj > a['b']]; before = [(a['a'] - r.tj) / 60 for a in same if r.tj < a['a']]
    ha = min(after) if after else 1e9; hb = min(before) if before else 1e9
    if hb <= 48 and hb < ha: return '① エリアの直前（48h以内）', None
    a = min((a for a in same if r.tj > a['b']), key=lambda a: r.tj - a['b'], default=None)
    beyond = None
    if a is not None:   # how far price already went past the area (in pips, trade direction)
        beyond = (r.entry - a['hi']) * 1e4 if r.side > 0 else (a['lo'] - r.entry) * 1e4
    for lim, nm in ((24, 'A 終わってから1日以内'), (72, 'B 1〜3日後'), (168, 'C 3〜7日後'), (336, 'D 7〜14日後')):
        if ha <= lim: return nm, beyond
    return 'E 関係ない（14日超・または同方向エリア無し）', beyond
T[['pos', 'beyond']] = T.apply(lambda r: pd.Series(cls(r)), axis=1)
g = lambda x: pd.Series({'回数': len(x), '勝率%': round((x.R > 0).mean() * 100), '平均R': round(x.R.mean(), 2), '合計R': round(x.R.sum(), 1),
                         'エリアから先の距離pips(中央値)': round(x.beyond.dropna().median(), 0) if x.beyond.notna().any() else None})
print(T.groupby('pos').apply(g).to_string())
L = T[T.pos.str[0].isin(list('ABC'))]
print('\n終わった後 3日以内・7日以内のトレードを、価格がエリアからどれだけ先か（エリアの値幅の端から）で分けると')
L = L.assign(dist=pd.cut(L.beyond, [-1e9, 0, 30, 60, 1e9], labels=['エリアの値幅に戻っている', '0〜30pips先', '30〜60pips先', '60pips超先']))
print(L.groupby('dist').apply(g).to_string())
print('\nA〜C の内訳（EA 別）'); print(L.groupby(L.key.str.split('@').str[0]).R.agg(['count', 'sum']).round(1).T.to_string())
