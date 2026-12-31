# 12/31 review22: あなた「そもそも 1波を割ってないという条件で分けるのがおかしい。前の 2 つの条件が効いてるとなったが、他にもないか考えて。6810 を 1 つの条件で分けたい、いくつか出したい」
#  → results/eu21c/review22.md（読むだけ）。review20 の 1 つの条件の表に足りない「伸び率だけ（1波を割ったかは見ない）」を、土台（外す 1 番の後・H4 4波以降、9 通貨）で出す。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review21.py').read().split("G = [")[0])
r31 = lambda e: e['ew4'].get('r31')
CUT = [(0, 1.0), (1.0, 1.34), (1.34, 2.2), (2.2, 99)]
o = ['# 伸び率だけで分ける（1波を割ったかは見ない、外す 1 番の後・H4 4波以降、9 通貨）', '', H, HL]
for a, b in CUT:
    g = [e for e in AL if r31(e) is not None and a <= r31(e) < b]; o.append(L(f'伸び率 {a}〜{b if b < 99 else ""}', grade(g)))
g = [e for e in AL if r31(e) is None]; o.append(f"| 伸び率なし | {len(g)} | | | | | | |")
g = [e for e in AL if r31(e) is not None and not (1.34 <= r31(e) < 2.2)]; o.append(L('伸び率 1.34〜2.2 以外', grade(g)))
o += ['', '| 伸び率 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
for a, b in CUT:
    o.append(f'| {a}〜{b if b < 99 else ""} | ' + ' | '.join((lambda v: f"{100*sum(x['mfe']>=2 for x in v)/len(v):.0f}%（{len(v)}）" if v else '—')([x for x in AL if x['_s'] == p and r31(x) is not None and a <= r31(x) < b]) for p, _ in P) + ' |')
open(f'{ER}/results/eu21c/review22.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
