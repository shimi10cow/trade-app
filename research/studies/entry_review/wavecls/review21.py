# 12/31 review21: あなた「（◎から伸び率を外して、1波を割っていない所だけにした時の数字も並べて見る）はい」→ results/eu21c/review21.md（読むだけ）。
#  土台は review20 と同じ（外す 1 番の後・H4 4波以降、9 通貨）。1波を割っていない（全部）と、伸び率で分けた所と、◎ を並べる。分岐（H4 4波・クロス済み・押し 3 回目以上）も、◎ と「割っていない（全部）」で並べる。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
src = open(f'{ER}/wavecls/review20.py').read().split("L = lambda nm, s:")[0]; exec(src)
L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {-s['dr']/s['n']:+.2f} | {-s['dr']:+d}R | {s['z']:+.1f} | {s['cnt']-s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% |"
H = '| 分け方 | 件数 | 2R | 1 件あたり R | 合計 | たまたま度 z | 土台より高い通貨 | 前半・後半 |'; HL = '|---|---|---|---|---|---|---|---|'
b1 = lambda e: e['ew4'].get('b1'); r31 = lambda e: e['ew4'].get('r31')
nb = lambda e: b1(e) is False
dm = lambda e: nb(e) and r31(e) is not None and r31(e) < 1.34
G = [('土台（H4 4波以降）', lambda e: True),
     ('1波を割っていない（全部）', nb),
     ('　うち 伸び率 1.0 未満', lambda e: nb(e) and r31(e) is not None and r31(e) < 1.0),
     ('　うち 伸び率 1.0〜1.34', lambda e: nb(e) and r31(e) is not None and 1.0 <= r31(e) < 1.34),
     ('　うち 伸び率 1.34〜2.2', lambda e: nb(e) and r31(e) is not None and 1.34 <= r31(e) < 2.2),
     ('　うち 伸び率 2.2 以上', lambda e: nb(e) and r31(e) is not None and r31(e) >= 2.2),
     ('◎（割っていない・伸び率 1.34 未満）', dm),
     ('1波を割った', lambda e: b1(e) is True),
     ('割ったか分からない（数えなし）', lambda e: b1(e) is None)]
o = ['# ◎ から伸び率を外すとどうなるか（9 通貨、外す 1 番の後・H4 4波以降）', '', '「伸び率」＝ H4 の 3波の伸び ÷ 1波の伸び。z と「土台より高い通貨」は、各通貨の土台（H4 4波以降）の 2R と比べた値。', '', H, HL]
for nm, f in G:
    g = [e for e in AL if f(e)]; s_ = grade(g)
    o.append(L(nm, s_) if s_ else f"| {nm} | {len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g) if g else 0:.0f}% | | | | | |")
o += ['', '## 通貨ごとの 2R（件数）', '', '| 分け方 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
for nm, f in G:
    o.append(f'| {nm} | ' + ' | '.join((lambda v: f"{100*sum(x['mfe']>=2 for x in v)/len(v):.0f}%（{len(v)}）" if v else '—')([x for x in AL if f(x) and x['_s'] == p]) for p, _ in P) + ' |')
BR = [('H4 がちょうど 4波', lambda e: own(e, 'H4').get('n') == 4), ('H4 5波以上', lambda e: (own(e, 'H4').get('n') or 0) >= 5),
      ('H1 クロス済み・75 が向き', lambda e: e['_f']['MA のクロス'] == 'クロス済み・75 が向き'), ('押し 3 回目以上', lambda e: e['_f']['押し'] == '押し 3 回目以上'),
      ('段階「進んだ」', lambda e: e['_f']['段階'] == '進んだ'), ('H4 の調整が逆 4波', lambda e: (((e['lab'].get('H4') or {}).get('opp') or {}).get('n')) == 4)]
o += ['', '## 分岐を並べる', '', '| 分岐 | ◎ | 割っていない（全部） | 割っていない・伸び率 1.34 以上 | 1波を割った |', '|---|---|---|---|---|']
s2 = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}" if g else '—'
for nm, f in BR:
    o.append(f"| {nm} | {s2([e for e in AL if f(e) and dm(e)])} | {s2([e for e in AL if f(e) and nb(e)])} | {s2([e for e in AL if f(e) and nb(e) and not dm(e)])} | {s2([e for e in AL if f(e) and b1(e) is True])} |")
open(f'{ER}/results/eu21c/review21.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
