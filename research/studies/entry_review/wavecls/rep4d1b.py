"""1/2 あなた「日足の 6 波以上を 6・7・8・9 波以上に分けて、H4 の押し 2・4・6 波ごとに」: rep4post と同じ（土台の切り＋HTLCUT 2R）。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4post.py')
K, h4n, dn, c, WS = G['K'], G['h4n'], G['dn'], G['c'], G['WS']
g = lambda e: '数えなし' if not dn(e) else f'{dn(e)} 波' if dn(e) <= 8 else '9 波以上'
O = [f'{i} 波' for i in range(1, 9)] + ['9 波以上', '数えなし']
out = ['# 日足の波（入りの向き）を細かく：H4 の押し 2・4・6 波ごと（線の切りの後、11 通貨、1/2）', '', '奇数＝日足の推進、偶数＝日足の押し。', '',
       '| 日足の波 | H4 押し 2 波 | H4 押し 4 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
for o in O:
    out.append(f'| {o} | ' + ' | '.join(c([e for e in K if h4n(e) == w and g(e) == o]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and g(e) == o])} |")
for t, f in (('奇数（推進）3 波以上', lambda e: dn(e) and dn(e) >= 3 and dn(e) % 2), ('偶数（押し）2 波以上', lambda e: dn(e) and dn(e) % 2 == 0), ('1 波', lambda e: dn(e) == 1)):
    out.append(f'| **{t}** | ' + ' | '.join(c([e for e in K if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and f(e)])} |")
open('results/rep4d1b_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
