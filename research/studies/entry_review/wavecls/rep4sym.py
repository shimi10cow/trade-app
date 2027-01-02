"""1/2 あなた「通貨でまだ絞っていない。悪い通貨があるはず」: 決めた切りの後、H4 押し 2・4・6 波 × 通貨。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
K, h4n, r, yr, c = G['K'], G['h4n'], G['r'], G['yr'], G['c']
ev = lambda L: 3 * r(L) / 100 - 1
WS = ['押し 4波', '押し 2波', '押し 6波']
def yy(L):
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    return f"{sum(1 for y in Y if ev(Y[y]) > 0)}/{len(Y)}"
out = ['# 通貨ごと（決めた切りの後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。最後の列＝押し 2・4・6 波まとめのプラスの年。', '',
       '| 通貨 | ' + ' | '.join(f'H4 {w}' for w in WS) + ' | まとめ | プラスの年 |', '|---' * 6 + '|']
S = sorted({e['_s'] for e in K}, key=lambda s: -r([e for e in K if e['_s'] == s and h4n(e) in WS]))
for s in S:
    L = [e for e in K if e['_s'] == s and h4n(e) in WS]
    out.append(f'| {s} | ' + ' | '.join(c([e for e in L if h4n(e) == w]) for w in WS) + f' | {c(L)} | {yy(L)} |')
L = [e for e in K if h4n(e) in WS]; out.append('| **全部** | ' + ' | '.join(c([e for e in L if h4n(e) == w]) for w in WS) + f' | {c(L)} | {yy(L)} |')
for cut in (['AUDUSD', 'USDCAD'], ['AUDUSD', 'USDCAD', 'EURUSD']):
    X = [e for e in L if e['_s'] not in cut]
    out.append(f"| 除く {'・'.join(cut)} | " + ' | '.join(c([e for e in X if h4n(e) == w]) for w in WS) + f' | {c(X)} | {yy(X)} |')
open('results/rep4sym_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
