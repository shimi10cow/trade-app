# 12/31 review34: あなた「BTC は日足も土日入りで全部回して。US500 と JP225 は回してもらって大丈夫」→ results/eu21c/review34.md（読むだけ）。10 通貨＋GOLD＋BTCUSD（土日入り bt21w、前の bt21 も並べる）＋US500＋JP225。まとめの行は 10 通貨・GOLD・BTCUSD・US500・JP225 ごと。
#  8 通貨（AUDUSD なし）、外す 1 番の後。全部の入り・土台（H4 4波・6波）・枝（土台 × H1 押し 2 回目以上）の 3 つ。通貨ごと・前半後半・年ごと。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21'), ('GOLD', 'go21'), ('BTCUSD', 'bt21w'), ('BTCUSD（土日なし・前）', 'bt21'), ('US500', 'us21'), ('JP225', 'jp21')]"))
P = [(n, E) for n, E in P if n != 'AUDUSD']; AL = [e for _, E in P for e in E]
n4 = lambda e: own(e, 'H4').get('n') or 0
S = [('全部の入り', lambda e: True), ('土台：H4 4波・6波', lambda e: n4(e) in (4, 6)), ('枝：土台 × H1 押し 2 回目以上', lambda e: n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2)]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
c = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}" if g else '—'
hd = '| ' + ' | '.join(n for n, _ in S) + ' |'
o = ['# 10 通貨＋GOLD・BTCUSD・US500・JP225（外す 1 番の後）', '', '各マスは 2R（件数）と 1 件あたり R（2R で +2、届かなければ −1 の目安）。', '',
     '## まとめ', '', '| | ' + ' | '.join(n for n, _ in S) + ' |', '|---|' + '---|' * len(S)]
for nm, f in (('10 通貨', lambda e: e['_s'] not in ('GOLD', 'BTCUSD', 'BTCUSD（土日なし・前）', 'US500', 'JP225')), ('14（前の BTCUSD を除く）', lambda e: e['_s'] != 'BTCUSD（土日なし・前）'), ('前半（〜2014）', lambda e: e['yr'] <= 2014), ('後半（2015〜）', lambda e: e['yr'] > 2014)):
    o.append(f'| {nm} | ' + ' | '.join(c([e for e in AL if f(e) and s(e)]) for _, s in S) + ' |')
o.append('| 合計 R | ' + ' | '.join(f"{tr([e for e in AL if s(e)]):+d}R" for _, s in S) + ' |')
o += ['', '## 通貨ごと', '', '| 通貨 ' + hd, '|---|' + '---|' * len(S)]
for nm, _ in P: o.append(f'| {nm} | ' + ' | '.join(c([e for e in AL if e['_s'] == nm and s(e)]) for _, s in S) + ' |')
o += ['', '## 年ごと（取ってある年は入っていない）', '', '| 年 ' + hd, '|---|' + '---|' * len(S)]
for y in sorted({e['yr'] for e in AL}): o.append(f'| {y} | ' + ' | '.join(c([e for e in AL if e['yr'] == y and s(e)]) for _, s in S) + ' |')
open(f'{ER}/results/eu21c/review34.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
