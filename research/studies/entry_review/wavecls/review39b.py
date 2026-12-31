# 12/31 review39b: あなた「これちょっと通貨ペア全部でやってほしい」→ FX 11 通貨（捨てた AUDUSD・CHFJPY・USDCAD・USDJPY・GBPUSD も入れる）を主にした。GOLD・BTC・指数はこの EA から外したので入れない。通貨ごとに「−0.40〜+0.21」とそれ以外も出す。
# (from review39) 12/31 review39: あなた「（12 時間の動き imp12 を）段 0・段 2 のところから確認してみてほしい」→ results/eu21c/review39b.md（読むだけ）。
#  段 0＝全部の入り（カット 1 の後）、段 2＝土台（H4 自分の向き 4・6 波）、段 3＝枝（参考）。6 通貨（確かめに 10 通貨）。
#  物差し：2R に届いた割合と tr（2R 届けば +2、届かなければ −1 の 1 件あたり）。A2 は枝しか計算していないので、段 3 だけ A2 も出す。
#  区切りは枝の 10 等分と同じ（比べやすくするため）。
import sys, json, numpy as np; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]"))
n4 = lambda e: own(e, 'H4').get('n') or 0
X = {}
X0 = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
SIX = ('AUDJPY', 'GBPJPY', 'ユーロドル', 'CADJPY', 'EURJPY', 'USDCHF')
im = lambda e: e['f'].get('imp12')
ED = [-99, -0.71, -0.40, -0.07, 0.21, 0.51, 0.72, 0.99, 1.23, 1.63, 99]
L0 = [e for e in AL if im(e) is not None]; L2 = [e for e in L0 if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
X.update(X0)
for e in L3: e['r2'] = X.get((e['_s'], e['te'], e['v']))
tr = lambda g: np.mean([2 if e['mfe'] >= 2 else -1 for e in g]) if g else 0
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
o = ['# 触れる前 12 時間の動き（imp12）を段 0・段 2 で（FX 11 通貨、参考に今の 6 通貨）', '',
     'imp12：触れる前 12 時間で、線に向かって動いた幅（ATR4）。+ ＝線に向かって動いて触れた、0 ＝ 12 時間前とほぼ同じ値段、− ＝線から離れる向きに動いていた（それでも触れた）。', '']
for nm, L in (('段 0 全部の入り（カット 1 の後）', L0), ('段 2 土台（H4 4・6 波）', L2), ('段 3 枝（参考）', L3)):
    g6 = L; s6 = [e for e in L if e['_s'] in SIX]
    o += [f'## {nm}：11 通貨 {len(g6)} 件・2R {p2(g6):.0f}%・tr {tr(g6):+.2f}　／　6 通貨 {len(s6)} 件・2R {p2(s6):.0f}%', '',
          '| 12 時間の動き | 件数 | 2R に届いた | tr | 前半・後半（2R） | 6 通貨の 2R（件数） |' + (' A2（10 通貨） |' if L is L3 else ''), '|---|---|---|---|---|---|' + ('---|' if L is L3 else '')]
    for i in range(10):
        f = lambda e: ED[i] < im(e) <= ED[i + 1]; g = [e for e in g6 if f(e)]; g10 = [e for e in s6 if f(e)]
        a = [e for e in g if e['yr'] <= 2014]; b = [e for e in g if e['yr'] > 2014]
        rng = f"{'' if i == 0 else f'{ED[i]:+.2f}'}〜{'' if i == 9 else f'{ED[i+1]:+.2f}'}"
        o.append(f"| {rng} | {len(g)} | {p2(g):.0f}% | {tr(g):+.2f} | {p2(a):.0f}%・{p2(b):.0f}% | {p2(g10):.0f}%（{len(g10)}） |" + (f" {np.mean([e['r2'] for e in g if e['r2'] is not None]):+.2f} |" if L is L3 else ''))
    o.append('')
o += ['## 通貨ごと：「−0.40〜+0.21」とそれ以外（2R に届いた割合、件数）', '', '| 通貨 | 段 0 中・外 | 段 2 中・外 | 段 3 中・外 |', '|---|---|---|---|']
mid = lambda e: -0.40 < im(e) <= 0.21; up = 0
for p in sorted({e['_s'] for e in L0}):
    c = []
    for L in (L0, L2, L3):
        a = [e for e in L if e['_s'] == p and mid(e)]; b = [e for e in L if e['_s'] == p and not mid(e)]; c.append(f"{p2(a):.0f}%（{len(a)}）・{p2(b):.0f}%（{len(b)}）")
    o.append(f"| {p} | " + ' | '.join(c) + ' |')
open(f'{ER}/results/eu21c/review39b.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
