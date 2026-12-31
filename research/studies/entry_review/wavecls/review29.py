# 12/31 review29: あなた「（通貨の判断に）◎入れるのおかしいでしょ」→ results/eu21c/review29.md（読むだけ）。通貨ごとに、全部の入り・土台（H4 4波・6波）・枝（土台 × H1 押し 2 回目以上）の 3 つ（外す 1 番の後）。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0
S = [('全部の入り', lambda e: True), ('土台：H4 4波・6波', lambda e: n4(e) in (4, 6)), ('枝：土台 × H1 押し 2 回目以上', lambda e: n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2)]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
c = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}"
o = ['# 通貨ごと：全部の入り・土台・枝（9 通貨、外す 1 番の後）', '', '各マスは 2R（件数）と 1 件あたり R（2R で +2、届かなければ −1 の目安）。', '', '| 通貨 | ' + ' | '.join(n for n, _ in S) + ' |', '|---|' + '---|' * len(S)]
for nm, _ in P + [('9 通貨', None)]:
    o.append(f'| {nm} | ' + ' | '.join(c([e for e in AL if (nm == '9 通貨' or e['_s'] == nm) and f(e)]) for _, f in S) + ' |')
open(f'{ER}/results/eu21c/review29.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
