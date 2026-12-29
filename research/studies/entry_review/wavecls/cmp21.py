# 12/30 回し直しの結果を前（full20）と比べる表 → results/<WNAME>/cmp21.md（読むだけ、決めるのはあなた）
import json, os, collections
W = os.environ['WNAME']; R = f'results/{W}'; O = 'results/full20'
key = lambda e: (e['t0'], e['te'], e['v'])
A = json.load(open(f'{R}/all.json')); A0 = json.load(open(f'{O}/all.json'))
ld = lambda d, n: {tuple(x) for x in json.load(open(f'{d}/{n}.json'))}
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g) if g else 0
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
out = [f'# 回し直し {W} と前（full20）の比べ', '', '2R ＝ 損切りより先に 2R 届いた割合（件数）期待値（2R 届けば +2、届かなければ −1）偶数年・奇数年。', '']
same = {key(e) for e in A} == {key(e) for e in A0}
out += ['## 1. 入りが前と同じか', '', f"- 入りの数：前 {len(A0)}、今回 {len(A)}。入りの並び（触れた時刻・入った時刻・向き）が前と{'全部同じ' if same else '違う'}。",
        f"- 損切り・2R の結果が同じ入り：{sum(1 for e, f in zip(sorted(A, key=key), sorted(A0, key=key)) if key(e) == key(f) and e['mfe'] == f['mfe'] and e['sl'] == f['sl'])} / {len(A)}", '']
K1, K2, K2o = ld(R, 'keep1'), ld(R, 'keep2a'), ld(R, 'keep2a_old'); K10, K20 = ld(O, 'keep1'), ld(O, 'keep2a')
S = lambda K: [e for e in A if key(e) in K]
out += ['## 2. 段ごと（入り足ごとに 1 件）', '', '| 段 | 前（full20） | 今回 |', '|---|---|---|',
        f"| 全部 | {cell([e for e in A0 if e['dup'] == 1])} | {cell([e for e in A if e['dup'] == 1])} |",
        f"| 1 段目の後（keep1） | {cell([e for e in A0 if key(e) in K10])} | {cell(S(K1))} |",
        f"| 2 段目の後（keep2a、H1 の TL だけ × 開き 2.66 以上を外す） | {cell([e for e in A0 if key(e) in K20])} | 格上げ後の名前で {cell(S(K2))}／格上げ前の名前で {cell(S(K2o))} |", '',
        f"- 格上げで、2 段目で外れなくなった入り（H1 の TL だけ → H4 の線）：{cell([e for e in A if key(e) in K2 and key(e) not in K2o])}", '']
U = [e for e in A if e.get('tlup')]; C = collections.Counter(f"{k.split()[-1]}→{v[0].split()[-1]}（{'2 点が上の足の点' if v[2] == 'a' else '同じ所に上の足の点 2 つの線'}）" for e in U for k, v in e['tlup'].items())
out += ['## 3. TL の格上げ（全部の入り）', '', f"- 格上げのあった入り：{len(U)} / {len(A)}", *[f'- {k}：{n}' for k, n in sorted(C.items())],
        f"- 1 段目の後で、H1 の TL だけ だった入り：前の名前で {sum(1 for e in S(K1) if e.get('hk0', e['hk']) == '推進TL H1')}、格上げ後 {sum(1 for e in S(K1) if e['hk'] == '推進TL H1')}", '']
CX = json.load(open(f'{R}/wide_ctx.json')) if os.path.exists(f'{R}/wide_ctx.json') else []
for c in CX: c['yr'] = __import__('datetime').datetime.fromtimestamp(c['te'] * 60, __import__('datetime').UTC).year
out += ['## 4. 調整TL の決まりで止まった触れ（その決まりがなければ入っていた所、記録だけ）', '', '| 止めた決まり | 2R |', '|---|---|']
for w in sorted({c['ctwhy'] for c in CX}): out.append(f"| {w} | {cell([c for c in CX if c['ctwhy'] == w])} |")
out += [f"| 合わせて | {cell(CX)} |", '', f"比べ：今の入り（全部） {cell(A)}", '']
RC = json.load(open(f'{R}/rec.json')); rk = lambda e: RC[f"{e['t0']},{e['te']},{e['v']}"]
E2 = S(K2)
out += ['## 5. 足した記録（2 段目の後 keep2a で）', '', '### 高値更新だけの入り', '', '| 形 | 2R |', '|---|---|',
        f"| 出入口・ネックが前 24 時間で一番高い（高値更新だけ） | {cell([e for e in E2 if rk(e)['newhi']])} |", f"| それ以外 | {cell([e for e in E2 if rk(e)['newhi'] is False])} |", '',
        '### 直前の H1 レベルの逆行（h1imp）', '', '| h1imp（ATR4） | 2R |', '|---|---|']
for lo, hi in ((0, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3), (3, 99)): out.append(f"| {lo}〜{hi if hi < 99 else ''} | {cell([e for e in E2 if lo <= rk(e)['h1imp'] < hi])} |")
P3 = json.load(open(f'{R}/h1pbx3.json')) if os.path.exists(f'{R}/h1pbx3.json') else {}
pk = lambda e: P3.get(f"{e['t0']},{e['te']},{e['v']}")
out += ['', '### H1 の押しの回数（クロス後、案 D の数え）', '', '| 押し | 前の数え（pba） | 案 D |', '|---|---|---|']
for n in (1, 2, 3, 4):
    lab = f'{n} 回目' if n < 4 else '4 回目以上'; f_ = (lambda x: x == n) if n < 4 else (lambda x: x >= 4)
    out.append(f"| {lab} | {cell([e for e in E2 if e['ma'].get('x') and f_(e['ma'].get('pba') or 0)])} | {cell([e for e in E2 if pk(e) and f_(pk(e)['pba2'])])} |")
open(f'{R}/cmp21.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
