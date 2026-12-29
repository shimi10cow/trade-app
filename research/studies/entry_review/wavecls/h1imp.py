# 12/30 あなた「（2004-02-16 は）2 月 13 日 23 時半ぐらいからの下落。1 時間レベルの下落のイメージ」→ H1 の足で測る（読むだけ）：
#  h1imp ＝ 入る前の H1 の足 24 本（時間でなく本数、週末をまたぐ）の中で、3 本以内に逆向きに動いた一番大きい幅（買いなら 高値 → その後 3 本以内の安値、ATR4）
#  h1ago ＝ その動きが終わってから入るまでの H1 の本数
#  2004-02-16 は 02-13 23:00 の高値 1.28898 → 02-14 01:00 の安値 1.27135（3 本で 3.1 ATR4）のはず。
import json, sys, numpy as np, pandas as pd
SP = '/tmp/claude-0/s/784052288241/scratchpad'; R = '/home/user/trade-app/research/studies/entry_review/results/full20'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
m = pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X = m.resample('1h').agg({'h': 'max', 'l': 'min'}).dropna(); J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); H, L = X.h.values, X.l.values
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; U = json.load(open(f'{R}/tlup.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
NB, W = int(sys.argv[1]) if len(sys.argv) > 1 else 24, 3
def feat(e):
    v, a4 = e['v'], e['a4']; k1 = J.searchsorted(e['te'] - 60, 'right') - 1   # last H1 bar that has ended before the entry
    best, ago = 0.0, None
    for i in range(max(0, k1 - NB + 1), k1 + 1):
        for k in range(i, min(k1, i + W - 1) + 1):
            d = (H[i] - L[k]) if v > 0 else (H[k] - L[i])
            if d > best: best, ago = d, k1 - k
    return dict(h1imp=round(float(best / a4), 2), h1ago=None if ago is None else int(ago))
for e in E: e['x'] = feat(e)
json.dump({f"{e['t0']},{e['te']},{e['v']}": e['x'] for e in E}, open(f'{R}/h1imp_{NB}.json', 'w'))
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
ids = {'2004-02-16-0900': 'いらない「直前が強い下落すぎ」', '2006-02-17-0700': 'いらない「入りが遅い」', '2007-11-29-0030': 'いらない「ちょっと強い」', '2018-02-03-0000': 'いらない「直前だけ」', '2009-03-03-1515': 'いる', '2007-03-20-2000': '完璧'}
out = [f'# H1 レベルの直前の逆行（入る前の H1 {NB} 本、3 本以内の動き）', '', '## 外れの 6 件', '', '| 入り | 答え | h1imp（ATR4） | 何本前に終わった |', '|---|---|---|---|']
for e in E:
    s = pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')
    if s in ids and e['hk'].startswith('推進TL H1'): out.append(f"| {s} | {ids[s]} | {e['x']['h1imp']} | {e['x']['h1ago']} |")
TL = lambda e: all(z.startswith('推進TL') for z in U[f"{e['t0']},{e['te']},{e['v']}"].split('・'))
out += ['', '## h1imp で分ける', '', '| h1imp | 全部 | 線が TL だけ（格上げ後） | 水平線が入っている |', '|---|---|---|---|']
for lo, hi in ((0, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3), (3, 99)):
    g = [e for e in E if lo <= e['x']['h1imp'] < hi]
    out.append(f"| {lo}〜{hi if hi < 99 else ''} | {cell(g)} | {cell([e for e in g if TL(e)])} | {cell([e for e in g if not TL(e)])} |")
open(f'{R}/h1imp_{NB}.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
up = [e for e in E if U[f"{e['t0']},{e['te']},{e['v']}"] != e['hk']]
add = ['', '## 格上げされた入りの中（TL H1 → H4 など）', '', '| h1imp | 2R |', '|---|---|']
for lo, hi in ((0, 2), (2, 99)): add.append(f"| {lo}〜{hi if hi < 99 else ''} | {cell([e for e in up if lo <= e['x']['h1imp'] < hi])} |")
open(f'{R}/h1imp_{NB}.md', 'a').write('\n'.join(add) + '\n'); print('\n'.join(add))
