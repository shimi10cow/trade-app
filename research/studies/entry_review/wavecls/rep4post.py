"""1/2 あなた「線の切り（HTLCUT 2R）で余計なものが切れたはず。もう一回、根拠・H1 の波・日足の波ごとの成績を出して。H4 の波ごとに EA を考えるでいいか」:
土台の切り（K）＋HTLCUT（2R）の後で、H4 の押し 2・4・6 波ごとに、根拠（basis）・H1 の波・日足の波（入りの向き）。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections, sys, os
os.environ['HTLCUT'] = '1'; sys.path.insert(0, 'wavecls')
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4allw.py')
import htlcut
K0, h4n, r, yr, ev, basis, n, dn, M = G['K'], G['h4n'], G['r'], G['yr'], G['ev'], G['basis'], G['n'], G['dn'], G['M']
K = [e for e in K0 if h4n(e) and htlcut.keep(e)]
def c(L):
    if len(L) < 30: return f'（{len(L)} 件）' if L else '—'
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"{r(L):.0f}%・{ev(L):+.2f}R（{len(L)}）前{r(h) or 0:.0f}・後{r(k) or 0:.0f}・年{sum(1 for y in Y if ev(Y[y]) > 0)}/{len(Y)}"
WS = ['押し 2波', '押し 4波', '押し 6波']
def tab(title, key, order):
    out = [f'## {title}', '', '| 分け | ' + ' | '.join(WS) + ' | 押し 2・4・6 波 |', '|---' * 5 + '|']
    for g in order:
        out.append(f'| {g} | ' + ' | '.join(c([e for e in K if h4n(e) == w and key(e) == g]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and key(e) == g])} |")
    return out + ['']
h1g = lambda e: '数えなし' if not n(e) else f'{n(e)} 波' if n(e) <= 6 else '7 波以上'
d1g = lambda e: '数えなし' if not dn(e) else f'{dn(e)} 波' if dn(e) <= 5 else '6 波以上'
bs = collections.Counter(basis(e) for e in K if h4n(e) in WS)
out = ['# 線の切り（HTLCUT 2R）の後：根拠・H1 の波・日足の波（11 通貨、1/2）', '', '| 全体 | ' + ' | '.join(WS) + ' | 押し 2・4・6 波 |', '|---' * 5 + '|',
       '| 全部 | ' + ' | '.join(c([e for e in K if h4n(e) == w]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS])} |",
       '| H1 の MA ok | ' + ' | '.join(c([e for e in K if h4n(e) == w and M(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and M(e)])} |",
       '| H1 の MA ok でない | ' + ' | '.join(c([e for e in K if h4n(e) == w and not M(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and not M(e)])} |", '']
out += tab('根拠', basis, [b for b, _ in bs.most_common()])
out += tab('H1 の波（入りの向き）', h1g, ['1 波', '2 波', '3 波', '4 波', '5 波', '6 波', '数えなし'])
out += tab('日足の波（入りの向き）', d1g, ['1 波', '2 波', '3 波', '4 波', '5 波', '6 波以上', '数えなし'])
open('results/rep4post_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
