# 12/31 review60: あなた「4 波の入りを波の位置で分けてみたい」（H4 も最後の方の波なら、上の足も下の足も最後の伸びを狙っている）→ results/eu21c/review60.md（読むだけ）。
#  H1 の数え＝案 1（h1hold2.json）。枝（押し 2 回目以上）、カット 1・2 の後、A2。H4 の波＝入りの時点の H4 の自分の向きの数え（土台なので 4 か 6）。日足の波も。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review59.py').read().split("o = ['# H1 の数え 3 つ")[0]
exec(src)
h4 = lambda e: (own(e, 'H4') or {}).get('n')
H1K = [('1・3・5 波', lambda e: n3(e) in (1, 3, 5)), ('2 波', lambda e: n3(e) == 2), ('4 波', lambda e: n3(e) == 4), ('6 波', lambda e: n3(e) == 6), ('8 波以上', lambda e: isinstance(n3(e), int) and n3(e) >= 7), ('全部', lambda e: True)]
def c(g):
    s = st(g); return f"{len(g)}・{p2(g):.0f}%・{s[2]:+.2f}・{s[4]:.2f}" if s and len(g) >= 3 else (f"{len(g)}" if g else '—')
o = ['# H1 の波 × 上の足の波の位置（H1 は案 1 の数え）', '', '枝（押し 2 回目以上）、カット 1・2 の後、A2。各欄：件数・2R・1 件 R・PF。H4 4 波＝H4 の押し 4（5 波を狙う）、H4 6 波＝H4 の押し 6（7 波を狙う）。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    o += [f'## {lab}：H1 × H4', '', '| H4 ＼ H1 | ' + ' | '.join(k for k, _ in H1K) + ' |', '|---' * (len(H1K) + 1) + '|']
    for hn in (4, 6): o.append(f'| H4 {hn} 波 | ' + ' | '.join(c([e for e in M if h4(e) == hn and kf(e)]) for _, kf in H1K) + ' |')
    o += ['', f'## {lab}：H1 4 波（と比べる用の H1 2・6 波）× 日足の波', '', '| 日足の波 | H1 4 波・H4 4 波 | H1 4 波・H4 6 波 | H1 2・6 波（比べる用） |', '|---|---|---|---|']
    for dw in ('1波', '2波', '3波', '4波', '5波以上', '数えなし'):
        D = [e for e in M if e['_f'].get('日足の波') == dw]
        o.append(f"| 日足 {dw} | {c([e for e in D if n3(e) == 4 and h4(e) == 4])} | {c([e for e in D if n3(e) == 4 and h4(e) == 6])} | {c([e for e in D if n3(e) in (2, 6)])} |")
    o.append('')
open(f'{ER}/results/eu21c/review60.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
