# 12/30 候補 (1) H4 の局面（あなた「1 からいこう」「4波以降は、1波の高値を割ってきているか＝3波であまり上がれていないか。伸び率は 1波も 3波も見てもいい」）
#  2 段目の後（full21 keep2a、1415 件）、押しは案 D。H4 の波の数え（自分の向き）ごとに：
#   w1 ＝ 1波の長さ（起点 → 1、H4 ATR）、r31 ＝ 3波 ÷ 1波（3波＝2 → 3）、b1 ＝ 4波（決まった 4、まだなら今までの安値）が 1波の高値を割ったか（ヒゲ、買いなら 4 が 1 より下）、b1x ＝ その幅（H4 ATR）
#  （labelwide.py の ew、12/28 に足した記録。入った時点の数え）→ results/full21/h4ph.md（読むだけ）
import json, numpy as np
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/full21'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; PB = json.load(open(f'{R}/h1pbx3.json'))
LB = {(x['te'], x['v']): x for x in json.load(open(f'{R}/labels.json'))}
E = [e for e in A if (e['t0'], e['te'], e['v']) in K]
for e in E:
    k = f"{e['t0']},{e['te']},{e['v']}"; e['pbn'] = PB[k]['pba2'] if k in PB else (e['ma'].get('pba') or 0)
    e['ew4'] = ((LB.get((e['te'], e['v'])) or {}).get('ew') or {}).get('H4', {}).get('own') or {}
n4 = lambda e: ((e['lab'].get('H4') or {}).get('own') or {}).get('n')
wv = lambda e: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(n4(e))
pb = lambda e: 'クロス前' if not e['ma'].get('x') else ('押し 1 回目' if e['pbn'] <= 1 else '押し 2 回目' if e['pbn'] == 2 else '押し 3 回目以上')
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
q = lambda key: [float(np.percentile([e['ew4'][key] for e in E if e['ew4'].get(key) is not None], p)) for p in (33.3, 66.7)]
Q1, Q3 = q('w1'), q('r31')
bw = lambda x, Q, u: '—' if x is None else (f'短い（{Q[0]:.1f} 未満）' if x < Q[0] else f'中（{Q[0]:.1f}〜{Q[1]:.1f}）' if x < Q[1] else f'長い（{Q[1]:.1f} 以上）') if u == 'w' else ('—' if x is None else f'小さい（{Q[0]:.2f} 未満）' if x < Q[0] else f'中（{Q[0]:.2f}〜{Q[1]:.2f}）' if x < Q[1] else f'大きい（{Q[1]:.2f} 以上）')
w1b = lambda e: bw(e['ew4'].get('w1'), Q1, 'w'); r3b = lambda e: bw(e['ew4'].get('r31'), Q3, 'r')
b1b = lambda e: '—' if e['ew4'].get('b1') is None else ('割った（4 が 1波の高値より下）' if e['ew4']['b1'] else '割っていない')
W = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']; PBK = ['クロス前', '押し 1 回目', '押し 2 回目', '押し 3 回目以上']
def tab(title, rows, cols, f, g):
    o = [f'### {title}', '', '| ' + ' | '.join([''] + cols) + ' |', '|' + '---|' * (len(cols) + 1)]
    for r in rows: o.append('| ' + ' | '.join([r] + [cell([e for e in E if f(e) == r and g(e) == c]) for c in cols]) + ' |')
    return o + ['']
out = ['# 候補 (1) H4 の局面（2 段目の後 1415 件、押しは案 D）', '', f'全体 {cell(E)}', '',
       f'1波の長さ w1（H4 ATR）の境：{Q1[0]:.1f}・{Q1[1]:.1f}（3 等分）。3波 ÷ 1波 r31 の境：{Q3[0]:.2f}・{Q3[1]:.2f}（3 等分）。', '']
out += ['## H4 の波', '', '| H4 の波 | 2R |', '|---|---|'] + [f'| {w} | {cell([e for e in E if wv(e) == w])} |' for w in W] + ['']
out += tab('H4 の波 × 押しの回数（案 D）', W, PBK, wv, pb)
L1 = [f'短い（{Q1[0]:.1f} 未満）', f'中（{Q1[0]:.1f}〜{Q1[1]:.1f}）', f'長い（{Q1[1]:.1f} 以上）', '—']
L3 = [f'小さい（{Q3[0]:.2f} 未満）', f'中（{Q3[0]:.2f}〜{Q3[1]:.2f}）', f'大きい（{Q3[1]:.2f} 以上）', '—']
out += tab('H4 の波 × 1波の長さ', W[:5], L1, wv, w1b)
out += tab('H4 の波 × 3波 ÷ 1波（3波の伸び率）', ['3波', '4波', '5波以上'], L3, wv, r3b)
out += tab('H4 の波 × 4波が 1波の高値を割ったか', ['4波', '5波以上'], ['割った（4 が 1波の高値より下）', '割っていない', '—'], wv, b1b)
F4 = lambda e: wv(e) in ('4波', '5波以上')
o = ['### 4波以降：1波割れ × 3波の伸び率', '', '| ' + ' | '.join([''] + L3[:3]) + ' |', '|---|---|---|---|']
for b in ('割った（4 が 1波の高値より下）', '割っていない'): o.append('| ' + ' | '.join([b] + [cell([e for e in E if F4(e) and b1b(e) == b and r3b(e) == c]) for c in L3[:3]]) + ' |')
out += o + ['']
o = ['### 4波以降：1波割れ × 押しの回数', '', '| ' + ' | '.join([''] + PBK) + ' |', '|' + '---|' * 5]
for b in ('割った（4 が 1波の高値より下）', '割っていない'): o.append('| ' + ' | '.join([b] + [cell([e for e in E if F4(e) and b1b(e) == b and pb(e) == c]) for c in PBK]) + ' |')
out += o + ['']
open(f'{R}/h4ph.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
