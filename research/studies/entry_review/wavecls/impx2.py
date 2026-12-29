# 12/30 直前の逆行（入る直前）：記録済みの imp12・fast2 は「触れる前 12 時間」なので、触れてから入るまでの強い逆行は見ていない。
#  ここで新しく測る（読むだけ・回し直しなし）：
#   leg   ＝ 入りの直前の脚：出入口・ネックの山（nk の tn,pn）から底（tb,pb）までの幅（ATR4）。買いなら下げ、売りなら上げ
#   legh  ＝ その脚にかかった時間（時間）、legs ＝ leg ÷ legh（1 時間あたりの速さ）
#   anti2 ＝ 入る前 6 時間で、逆向き（買いなら下）に 2 時間で一番大きく動いた幅（ATR4、M15 の終値）
import json, sys, numpy as np, pandas as pd
SP = '/tmp/claude-0/s/784052288241/scratchpad'; R = '/home/user/trade-app/research/studies/entry_review/results/full20'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X = m.resample('15min').agg({'c': 'last'}).dropna(); XJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); XC = X.c.values
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; U = json.load(open(f'{R}/tlup.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
def feat(e):
    nk = e['nk']; v, a4 = e['v'], e['a4']; leg = v * (nk['pn'] - nk['pb']) / a4; legh = max(0.25, (nk['tb'] - nk['tn']) / 60)
    i1 = XJ.searchsorted(e['te']); i0 = max(0, i1 - 24); c = XC[i0:i1 + 1]
    anti2 = max([(-v * (c[j + 8] - c[j])) for j in range(len(c) - 8)] or [0]) / a4
    return dict(leg=round(float(leg), 2), legh=round(float(legh), 2), legs=round(float(leg / legh), 2), anti2=round(float(anti2), 2))
for e in E: e['x'] = feat(e)
json.dump({f"{e['t0']},{e['te']},{e['v']}": e['x'] for e in E}, open(f'{R}/impx2.json', 'w'))
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
ids = {'2004-02-16-0900': 'いらない「直前が強い下落すぎ」', '2006-02-17-0700': 'いらない「入りが遅い」', '2007-11-29-0030': 'いらない「ちょっと強い」', '2018-02-03-0000': 'いらない「直前だけ」', '2009-03-03-1515': 'いる', '2007-03-20-2000': '完璧'}
out = ['# 入る直前の逆行（新しく測った、読むだけ）', '', 'leg＝入りの直前の脚（出入口・ネックの山 → 底）の幅 ATR4、legh＝その時間、legs＝1 時間あたりの速さ、anti2＝入る前 6 時間で逆向きに 2 時間で動いた一番大きい幅 ATR4。', '',
       '## 外れの 6 件', '', '| 入り | 答え | leg | legh | legs | anti2 |', '|---|---|---|---|---|---|']
for e in E:
    s = pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')
    if s in ids and e['hk'].startswith('推進TL H1'): x = e['x']; out.append(f"| {s} | {ids[s]} | {x['leg']} | {x['legh']} | {x['legs']} | {x['anti2']} |")
TL = lambda e: all(z.startswith('推進TL') for z in U[f"{e['t0']},{e['te']},{e['v']}"].split('・'))
for k in ('leg', 'legs', 'anti2'):
    v = sorted(e['x'][k] for e in E); c = np.percentile(v, [33.3, 66.7, 90])
    bins = [('下 1/3', lambda x: x < c[0]), ('中 1/3', lambda x: c[0] <= x < c[1]), ('上 1/3（上 10% を除く）', lambda x: c[1] <= x < c[2]), ('上 10%', lambda x: x >= c[2])]
    out += ['', f'## {k}（境目 {c[0]:.2f}・{c[1]:.2f}・{c[2]:.2f}）', '', '| | 全部 | 線が TL だけ（格上げ後） | 水平線が入っている |', '|---|---|---|---|']
    for nb, f in bins:
        g = [e for e in E if f(e['x'][k])]; out.append(f'| {nb} | {cell(g)} | {cell([e for e in g if TL(e)])} | {cell([e for e in g if not TL(e)])} |')
open(f'{R}/impx2.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
