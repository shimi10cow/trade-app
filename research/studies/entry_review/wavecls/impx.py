# 12/30 あなた「（外れの 6 件は）ラインが悪いんじゃなくて、エントリーの直前で逆に行きすぎてる。フラグ入れてなかったっけ？」
#  → 記録済みの w20feat の値（触れる前 12 時間）：imp12＝線に向かって動いた幅（ATR4）、fast2＝そのうち 2 時間で一番速く動いた幅（ATR4）、er12＝まっすぐさ（0〜1）。読むだけ。
import json, numpy as np, pandas as pd
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; U = json.load(open(f'{R}/tlup.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
ids = {'2004-02-16-0900': 'いらない「直前が強い下落すぎ」', '2006-02-17-0700': 'いらない「入りが遅い」', '2007-11-29-0030': 'いらない「ちょっと強い」', '2018-02-03-0000': 'いらない「直前だけ」',
       '2009-03-03-1515': 'いる', '2007-03-20-2000': '完璧'}
out = ['# 直前の動き（触れる前 12 時間）', '', '## 外れの 6 件', '', '| 入り | 答え | imp12 | fast2 | er12 |', '|---|---|---|---|---|']
for e in A:
    s = pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')
    if e['dup'] == 1 and s in ids and e['hk'].startswith('推進TL H1'): f = e['f']; out.append(f"| {s} | {ids[s]} | {f.get('imp12')} | {f.get('fast2')} | {f.get('er12')} |")
def tri(k):
    v = sorted(e['f'][k] for e in E if e['f'].get(k) is not None); c = np.percentile(v, [33.3, 66.7, 90]); return c
for k, nm in (('imp12', '12 時間で線に向かって動いた幅'), ('fast2', '2 時間で一番速い動き'), ('er12', 'まっすぐさ')):
    c = tri(k); bins = [('下 1/3', lambda x: x < c[0]), ('中 1/3', lambda x: c[0] <= x < c[1]), ('上 1/3（上 10% を除く）', lambda x: c[1] <= x < c[2]), ('上 10%', lambda x: x >= c[2])]
    out += ['', f'## {nm}（{k}、境目 {c[0]:.2f}・{c[1]:.2f}・{c[2]:.2f}）', '', '| | 全部 | 線が TL だけ（格上げ後） | 水平線が入っている |', '|---|---|---|---|']
    TL = lambda e: all(z.startswith('推進TL') for z in U[f"{e['t0']},{e['te']},{e['v']}"].split('・'))
    for nb, f in bins:
        g = [e for e in E if e['f'].get(k) is not None and f(e['f'][k])]
        out.append(f'| {nb} | {cell(g)} | {cell([e for e in g if TL(e)])} | {cell([e for e in g if not TL(e)])} |')
open(f'{R}/impx.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
