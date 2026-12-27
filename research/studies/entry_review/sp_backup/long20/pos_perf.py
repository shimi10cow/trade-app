"""Every EURUSD EA trade during the drawn period, by its position vs the nearest same-direction area: early(<=48h before) / first half / second half / late(<=48h after) / opposite-direction area / no area."""
import sys, json, glob, pandas as pd; sys.path.insert(0, '/home/user/trade-app')
from mt5_ea.live.report import server_to_jst_min
T = pd.read_pickle('eu5/trades.pkl'); T = T[T.R == T.R].reset_index(drop=True); T['tj'] = server_to_jst_min(T.t)
auto = json.load(open('review/data/auto_EURUSD.json')); A = []
for f in glob.glob('dbdump/areas/EURUSD-*.json'):
    o = json.load(open(f)); o = o.get('data', o)['objs']
    for x in o:
        if x['type'] in ('eb', 'es'):
            t2 = x.get('t2', x['t1']); A.append(dict(s=1 if x['type'] == 'eb' else -1, a=min(x['t1'], t2), b=max(x['t1'], t2), typ=auto.get(x['id'], {}).get('type', '?')))
lo, hi = min(a['a'] for a in A) - 2880, max(a['b'] for a in A) + 2880
T = T[(T.tj >= lo) & (T.tj <= hi)].copy(); H = 2880
def pos(r):
    best = None
    for a in A:
        if a['a'] - H <= r.tj <= a['b'] + H:
            if a['s'] != r.side: cand = ('逆方向のエリア中', a['typ'])
            elif r.tj < a['a']: cand = ('① エリアより前（48h以内）', a['typ'])
            elif r.tj > a['b']: cand = ('④ エリアの後（48h以内）', a['typ'])
            else: cand = ('② エリアの前半' if (r.tj - a['a']) / max(60, a['b'] - a['a']) < 0.5 else '③ エリアの後半', a['typ'])
            if best is None or (best[0].startswith('逆') and not cand[0].startswith('逆')) or cand[0][0] in '②③': best = cand
    return best or ('⑤ エリアと関係ない所', '')
T[['pos', 'typ']] = T.apply(lambda r: pd.Series(pos(r)), axis=1)
g = lambda x: pd.Series({'回数': len(x), '勝率%': round((x.R > 0).mean() * 100), '平均R': round(x.R.mean(), 2), '合計R': round(x.R.sum(), 1)})
print(f"期間 {pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=lo):%Y-%m-%d} 〜 {pd.Timestamp('1970-01-01') + pd.Timedelta(minutes=hi):%Y-%m-%d}  EA trades {len(T)}")
print(T.groupby('pos').apply(g).to_string())
print('\nby area type (same direction, ①〜④)')
S = T[T.pos.str[0].isin(list('①②③④'))]
print(S.groupby(['typ', 'pos']).apply(g).to_string())
