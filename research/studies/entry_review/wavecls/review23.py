# 12/31 review23: あなた「H4 4波以降の 6・8波の偶数波を入れるかも検討してもよい。4 と 6 で効く条件が違うならそれぞれで作るべき」「4 と 6 と 8 と 10 以降の偶数波の 4 つで出して」
#  → results/eu21c/review23.md（読むだけ）。外す 1 番の後の残り（9 通貨）で、H4 の自分の向きの波が 4・6・8・10 以上の偶数（＝押しの途中）の 4 組。
#  組ごとの全体・通貨ごと・前半後半、H1 の押し（クロス前・1・2・3 回目以上）、21 の見方それぞれを 4 組並べた表（2R・件数）。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0
GR = [('4波', lambda e: n4(e) == 4), ('6波', lambda e: n4(e) == 6), ('8波', lambda e: n4(e) == 8), ('10波以上の偶数', lambda e: n4(e) >= 10 and n4(e) % 2 == 0)]
odd = sum(1 for e in AL if n4(e) >= 4 and n4(e) % 2 == 0 and own(e, 'H4').get('ph') != '押し')
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
R2 = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）" if g else '—'
o = ['# H4 の押し（4・6・8・10 以上の偶数波）で分ける（9 通貨、外す 1 番の後）', '', f"元：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%。偶数波なのに押しでない入り：{odd} 件。各マスは 2R（件数）。", '',
     '## 組ごとの全体', '', '| 組 | 件数 | 2R | 1 件あたり R | 合計 | 前半 | 後半 |', '|---|---|---|---|---|---|---|']
G = {nm: [e for e in AL if f(e)] for nm, f in GR}
for nm, g in G.items():
    a = [e for e in g if e['yr'] <= 2014]; b = [e for e in g if e['yr'] > 2014]
    o.append(f"| {nm} | {len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g):.0f}% | {tr(g)/len(g):+.2f} | {tr(g):+d}R | {R2(a)} | {R2(b)} |")
o += ['', '## 通貨ごと', '', '| 組 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
for nm, g in G.items(): o.append(f'| {nm} | ' + ' | '.join(R2([x for x in g if x['_s'] == p]) for p, _ in P) + ' |')
o += ['', '## 見方ごとに 4 組を並べる', '', '各マスは 2R（件数）。件数 30 未満は「・」を付けた（少なくて当てにならない）。', '']
for k in keys:
    vs = sorted({e['_f'][k] for nm in G for e in G[nm]})
    o += [f'### {k}', '', '| 分け方 | ' + ' | '.join(G) + ' |', '|---|' + '---|' * len(G)]
    for v in vs:
        cells = []
        for nm in G:
            g = [e for e in G[nm] if e['_f'][k] == v]
            cells.append((R2(g) + ('・' if 0 < len(g) < 30 else '')) if g else '—')
        if all(c == '—' for c in cells): continue
        o.append(f'| {v} | ' + ' | '.join(cells) + ' |')
    o.append('')
open(f'{ER}/results/eu21c/review23.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
