# 12/31 review26: あなた「（H1 7波以上を）切る前に通貨ペア別の成績みたい」→ results/eu21c/review26.md（読むだけ）。
#  土台：外す 1 番の後、H4 4波・6波 × H1 押し 2 回目以上（9 通貨）。通貨ごとに、全部・H1 7波以上・H1 7波未満（切った後）。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0; n1 = lambda e: own(e, 'H1').get('n') or 0
B = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
c = lambda g: f"{len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g):.0f}% | {tr(g)/len(g):+.2f} | {tr(g):+d}R" if g else '0 | — | — | —'
o = ['# H4 4波・6波 × H1 押し 2 回目以上：通貨ごと、H1 7波以上を切る前と後（9 通貨、外す 1 番の後）', '',
     '「1 件あたり R」「合計」は 2R で +2、届かなければ −1 の目安。', '',
     '| 通貨 | 全部：件数 | 2R | 1 件あたり | 合計 | H1 7波以上：件数 | 2R | 1 件あたり | 合計 | 切った後：件数 | 2R | 1 件あたり | 合計 |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for nm, _ in P + [('9 通貨', None)]:
    g = [e for e in B if nm == '9 通貨' or e['_s'] == nm]
    o.append(f"| {nm} | {c(g)} | {c([e for e in g if n1(e) >= 7])} | {c([e for e in g if n1(e) < 7])} |")
open(f'{ER}/results/eu21c/review26.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
