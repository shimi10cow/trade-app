"""1/2 あなた「日足の 8 波以上の偶数（押し）、10 波以上の偶数、9 波以上の奇数（推進）を出して」: rep4d1b と同じ土台（線の切りの後）。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4post.py')
K, h4n, dn, c, WS = G['K'], G['h4n'], G['dn'], G['c'], G['WS']
R = [(f'{i} 波', lambda e, i=i: dn(e) == i) for i in range(6, 13)] + [('13 波以上', lambda e: (dn(e) or 0) >= 13)]
R += [('**偶数（押し）8 波以上**', lambda e: (dn(e) or 0) >= 8 and dn(e) % 2 == 0), ('**偶数（押し）10 波以上**', lambda e: (dn(e) or 0) >= 10 and dn(e) % 2 == 0),
      ('**奇数（推進）9 波以上**', lambda e: (dn(e) or 0) >= 9 and dn(e) % 2), ('**奇数（推進）11 波以上**', lambda e: (dn(e) or 0) >= 11 and dn(e) % 2),
      ('参考：偶数（押し）2〜6 波', lambda e: (dn(e) or 0) in (2, 4, 6)), ('参考：奇数（推進）3〜7 波', lambda e: (dn(e) or 0) in (3, 5, 7))]
out = ['# 日足の大きい波：偶数（押し）・奇数（推進）（線の切りの後、11 通貨、1/2）', '', '| 日足の波 | H4 押し 2 波 | H4 押し 4 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
for t, f in R:
    out.append(f'| {t} | ' + ' | '.join(c([e for e in K if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and f(e)])} |")
print('日足の最大', max(dn(e) or 0 for e in K), collections.Counter(dn(e) for e in K if h4n(e) in WS and (dn(e) or 0) >= 8))
open('results/rep4d1c_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
