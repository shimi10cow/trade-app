"""1/2 あなた「線の切りを押し 4 波だけでなく全体で見たら？全部に入れてもいいレベルかも」: rep4htl.py の切り（H4・日足の自動の線で、入りと逆に傾き割れていない線が
入りの向きに 2R までにあれば切る）を H4 の全部の波に当てる（土台の切り済み K）。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4htl.py')
K, h4n, r, yr, ev, cut = G['K'], G['h4n'], G['r'], G['yr'], G['ev'], G['cut']
def c(L):
    if len(L) < 20: return f'（{len(L)} 件）'
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"{r(L):.1f}%・{ev(L):+.2f}R（{len(L)}）前{r(h) or 0:.0f}・後{r(k) or 0:.0f}・年 {sum(1 for y in Y if ev(Y[y]) > 0)}/{len(Y)}"
W = [f'押し {x}波' for x in (2, 4, 6)] + ['押し 8波以上'] + [f'推進 {x}波' for x in (1, 3, 5, 7)] + ['推進 8波以上']
out = ['# 上位足の線の切りを H4 の全部の波に（11 通貨、1/2）', '', '| H4 の波 | 切りなし | 切られた入り（2R までに線） | 切った後 |', '|---|---|---|---|']
for w in W + ['押し 全部', '推進 全部', '全部']:
    f = (lambda e: h4n(e) and h4n(e).startswith('押し')) if w == '押し 全部' else (lambda e: h4n(e) and h4n(e).startswith('推進')) if w == '推進 全部' else (lambda e: bool(h4n(e))) if w == '全部' else (lambda e, w=w: h4n(e) == w)
    L = [e for e in K if f(e)]
    out.append(f"| {'**' + w + '**' if '全部' in w else w} | {c(L)} | {c([e for e in L if cut(e)])} | {c([e for e in L if not cut(e)])} |")
S = sorted({e['_s'] for e in K})
out += ['', '## 全部の波：通貨ごと（切りなし → 切った後）', '', '| 通貨 | 切りなし | 切った後 |', '|---|---|---|']
for s in S:
    L = [e for e in K if h4n(e) and e['_s'] == s]; out.append(f"| {s} | {c(L)} | {c([e for e in L if not cut(e)])} |")
open('results/rep4htlall_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
