# 1/1 review66: あなた「明らかに 1 時間はもう変わったよね、という所で過去の TL を使うのが嫌。75MA を 1 本割るぐらいなら反発と見られるので見なくていい。もっと後の感じ。
#  切り下げの回数も同じ。もう一つ、古い TL の角度が緩いやつは多分効かない」→ results/eu21c/review66.md（読むだけ）。根拠に H1 TL がある枝の入り（6 通貨、カット 1・2 の後、A2）。
#  ① 触れた時までの H1 の 24 本で、終値が 75MA の逆側（買いなら下）にあった本数。② 線の 2 点目の後の逆の動き（tlfam6 の段階）。③ 線の角度＝(2 点目 − 1 点目) ÷ H1 ATR を 24 時間あたりに直す（一番緩い線）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review65.py').read().split("X = [e for e in M if F(e)]")[0]
exec(src)
import numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/s/784052288241/scratchpad'); from rvlib import server_to_jst_min
SY = lambda e: 'EURUSD' if e['_s'] == 'ユーロドル' else e['_s']
HB = {}
for s in ('EURUSD', 'AUDJPY', 'GBPJPY', 'CADJPY', 'EURJPY', 'USDCHF'):
    m = pd.read_pickle(f'/tmp/claude-0/s/784052288241/scratchpad/{s}_long_server.pkl'); X = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); c = X.c.values; m75 = X.c.rolling(75).mean().values
    tr = np.maximum(X.h - X.l, np.maximum(abs(X.h - X.c.shift()), abs(X.l - X.c.shift()))).rolling(14).mean().values
    HB[s] = (J, c, m75, tr)
def below(e):
    J, c, m, tr = HB[SY(e)]; i = J.searchsorted(e['t0'], 'right') - 1 - 1   # 触れた時に閉じている H1 の足まで
    return int(sum(e['v'] * (c[k] - m[k]) < 0 for k in range(i - 23, i + 1)))
def ang(e):
    J, c, m, tr = HB[SY(e)]; a = []
    for x in e['_gx1']:
        if 'p1' in x and x['k'].endswith('H1'):
            i = J.searchsorted(x['t2']) - 1; a.append(e['v'] * (x['p2'] - x['p1']) / tr[i] / max(1, (x['t2'] - x['t1']) / 60) * 24)
    return min(a) if a else None
X = [e for e in M if F(e) and ang(e) is not None]
for e in X: e['_b75'] = below(e); e['_ang'] = ang(e); e['_stg'] = max((l['stage'][0] for l in F(e)))
def row(t, g):
    s = st(g); return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — |"
H = '| | 件数 | 2R | 合計 R | 1 件 | DD | PF |\n|---|---|---|---|---|---|---|'
o = ['# 「H1 はもう変わった」所で H1 TL を使うか（6 通貨、枝、カット 1・2 の後、A2）', '', f'根拠に H1 TL がある入り {len(X)} 件。', '',
     '## ① 触れた時までの H1 の 24 本のうち、終値が 75MA の逆側（買いなら下）だった本数', '', H]
for a, b in ((0, 1), (1, 3), (3, 6), (6, 12), (12, 25)): o.append(row(f'{a}〜{b - 1} 本', [e for e in X if a <= e['_b75'] < b]))
o += ['', '## ② 線の 2 点目の後の逆の動き（線が 2 本以上ある時は一番進んだ方）', '', H]
for s, t in (('A', 'A 転換なし'), ('B', 'B M15 だけ転換'), ('C', 'C H1 で逆の 1 波'), ('D', 'D H1 で逆の 1・2・3 波'), ('E', 'E H1 でそれ以上')): o.append(row(t, [e for e in X if e['_stg'] == s]))
o += ['', '## ③ 線の角度（24 時間で H1 ATR いくつ分上がるか、一番緩い線）', '', H]
for a, b in ((-99, 1), (1, 2), (2, 3), (3, 5), (5, 99)): o.append(row(f'{a if a > -99 else ""}〜{b if b < 99 else ""}', [e for e in X if a <= e['_ang'] < b]))
o += ['', '## ① × ③（1 件の R・件数）', '', '| 75MA の逆側 | 角度 2 未満 | 角度 2〜5 | 角度 5 以上 |', '|---|---|---|---|']
for a, b in ((0, 3), (3, 12), (12, 25)):
    cells = []
    for c_, d_ in ((-99, 2), (2, 5), (5, 99)):
        g = [e for e in X if a <= e['_b75'] < b and c_ <= e['_ang'] < d_]; s = st(g); cells.append(f"{s[2]:+.2f}・{len(g)}" if s else '—')
    o.append(f'| {a}〜{b - 1} 本 | ' + ' | '.join(cells) + ' |')
open(f'{ER}/results/eu21c/review66.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
