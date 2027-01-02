"""1/2 あなた「日足の逆のトレンドで数えると、今は逆の流れの 4 波・6 波（逆の流れの押し＝こちらの向きの戻り）に当たる所は弱いのでは。日足の入りの向きでは 1 波扱いになる所」:
決めた切りの後、H4 押し 4・2・6 波。行＝日足の逆向きの数え（lab.D1.opp：n と ph）、列＝日足の入りの向きの数え。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
K, h4n, c, dn = G['K'], G['h4n'], G['c'], G['dn']
on = lambda e: ((e['lab'].get('D1') or {}).get('opp') or {}).get('n')
OW = [('日足 1', lambda e: dn(e) == 1), ('日足 2', lambda e: dn(e) == 2), ('日足 3', lambda e: dn(e) == 3), ('日足 4', lambda e: dn(e) == 4), ('日足 6〜8', lambda e: dn(e) in (6, 8)), ('日足 数えなし', lambda e: not dn(e))]
OP = [('逆の数えなし', lambda e: not on(e))] + [(f'逆 {i} 波', lambda e, i=i: on(e) == i) for i in range(1, 7)] + [('逆 7 波以上', lambda e: (on(e) or 0) >= 7),
      ('**逆 4・6 波以上の偶数（逆の流れの押し）**', lambda e: (on(e) or 0) >= 4 and on(e) % 2 == 0), ('**逆 3 波以上の奇数（逆の流れの推進）**', lambda e: (on(e) or 0) >= 3 and on(e) % 2 == 1)]
out = ['# 日足の逆向きの数え × 入りの向きの数え（決めた切りの後、11 通貨、1/2）', '', '逆＝入りと逆の向き（買いなら下げ）の日足の数え。逆の偶数＝逆の流れの押し（こちらの向きへの戻り）。セル＝スプ込み 2R（件数）前半/後半。', '']
for w in ('押し 4波', '押し 2波', '押し 6波', 'まとめ'):
    L = [e for e in K if (h4n(e) == w if w != 'まとめ' else h4n(e) in ('押し 4波', '押し 2波', '押し 6波'))]
    out += [f"## H4 {w}" if w != 'まとめ' else '## H4 押し 2・4・6 波まとめ', '', '| 日足の逆の数え | 全体 | ' + ' | '.join(t for t, _ in OW) + ' |', '|---' * (len(OW) + 2) + '|']
    for t, f in OP: out.append(f'| {t} | {c([e for e in L if f(e)])} | ' + ' | '.join(c([e for e in L if f(e) and g(e)]) for _, g in OW) + ' |')
    out.append('')
open('results/rep4d1opp_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
