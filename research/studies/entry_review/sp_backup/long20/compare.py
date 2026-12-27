"""EA trades vs the user's areas for one symbol (only the period the areas cover).  python3 compare.py SYM
Each trade: 中（同方向エリア）/ 直前48h / 終了後1日 / 1〜3日 / 3〜14日 / 逆方向エリア中 / 無関係.  Each area: where the first EA came, or none."""
import sys, pandas as pd
from rvlib import trades, areas
sym = sys.argv[1]; T = trades(sym); A = areas(sym)
if not A: sys.exit(f'{sym}: no areas yet')
lo, hi = A[0]['a'] - 2880, max(a['b'] for a in A) + 14 * 1440; T = T[(T.tj >= lo) & (T.tj <= hi)].copy()
J = lambda m: pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=m)
ORDER = ['1 中（同方向エリア）', '2 直前（48h以内）', '3 終了後1日以内', '4 終了後1〜3日', '5 終了後3〜14日', '6 逆方向エリアの中', '7 無関係']
def cls(r):
    same = [a for a in A if a['s'] == r.side]
    if any(a['a'] <= r.tj <= a['b'] for a in same): return ORDER[0]
    if any(a['a'] <= r.tj <= a['b'] for a in A): return ORDER[5]
    hb = min([(a['a'] - r.tj) / 60 for a in same if r.tj < a['a']] or [1e9]); ha = min([(r.tj - a['b']) / 60 for a in same if r.tj > a['b']] or [1e9])
    if hb <= 48 and hb < ha: return ORDER[1]
    return ORDER[2] if ha <= 24 else ORDER[3] if ha <= 72 else ORDER[4] if ha <= 336 else ORDER[6]
T['pos'] = T.apply(cls, axis=1)
g = lambda x: pd.Series({'回数': len(x), '勝率%': round((x.R > 0).mean() * 100), '平均R': round(x.R.mean(), 2), '合計R': round(x.R.sum(), 1)})
pd.set_option('display.width', 250)
print(f'{sym}: areas {len(A)} ({J(A[0]["a"]):%Y-%m-%d} 〜 {J(max(a["b"] for a in A)):%Y-%m-%d}), EA trades in that period {len(T)}\n')
for src, x in T.groupby('src'):
    print(f'[{src}]'); print(x.groupby('pos').apply(g).reindex(ORDER).dropna().to_string(), '\n')
print('EA ごとの合計R（位置別）'); print(T.pivot_table(index='key', columns=T.pos.str[0], values='R', aggfunc='sum').round(1).fillna('').to_string())
print('\nエリアごと：最初に入った同方向の EA')
for a in A:
    x = T[(T.side == a['s']) & (T.tj >= a['a'] - 2880) & (T.tj <= a['b'] + 1440)].sort_values('tj')
    f = '入っていない' if not len(x) else f"{'早い' if x.tj.iat[0] < a['a'] else ('遅い' if x.tj.iat[0] > a['b'] else '中' + str(round((x.tj.iat[0] - a['a']) / max(60, a['b'] - a['a']) * 100)) + '%')} {x.key.iat[0]} {x.R.iat[0]:+.1f}R"
    print(f"  {J(a['a']):%Y-%m-%d} {'買' if a['s'] > 0 else '売'} {a['typ']:<12} {f}")
T.to_pickle(f'{sym}_compare.pkl')
