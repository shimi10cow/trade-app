"""1/2 あなた「日足の偶数 8 波は残す（10 以上を切る）。6・8 波はまとめて考える。4 と合わせるかはデータを見ながら」:
決めた切り（土台の切り＋線の切り 2R＋日足の奇数 5 以上・偶数 10 以上）の後で、日足を 1・2・3・4・6〜8 波に分けて H4 押し 2・4・6 波ごと。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4post.py')
K0, h4n, dn, c, WS = G['K'], G['h4n'], G['dn'], G['c'], G['WS']
dcut = lambda e: (dn(e) or 0) >= 5 and dn(e) % 2 == 1 or (dn(e) or 0) >= 10 and dn(e) % 2 == 0
K = [e for e in K0 if not dcut(e)]
GR = [('1 波', lambda e: dn(e) == 1), ('2 波', lambda e: dn(e) == 2), ('3 波', lambda e: dn(e) == 3), ('4 波', lambda e: dn(e) == 4), ('6・8 波', lambda e: dn(e) in (6, 8)),
      ('4・6・8 波', lambda e: dn(e) in (4, 6, 8)), ('数えなし', lambda e: not dn(e)), ('**全部**', lambda e: True)]
out = ['# 日足の波の塊（決めた切りの後、11 通貨、1/2）', '', '決めた切り＝土台の切り＋線の切り（2R）＋日足の推進（奇数）5 波以上・押し（偶数）10 波以上。8 波は残る。', '',
       '| 日足の波 | H4 押し 2 波 | H4 押し 4 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
for t, f in GR:
    out.append(f'| {t} | ' + ' | '.join(c([e for e in K if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and f(e)])} |")
open('results/rep4d1g_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
