# 12/31 review12: あなた「OK（外す候補の順で 1 つずつ外した表）。ちなみに 1 番の開き 2.66ATR 以上はデータから出したんですよね。ロジックは通ってないけど、ある程度幅を見た方がいいかも」
#  → results/eu21c/review12.md（読むだけ）。① 20 と 75 の開き（ATR）を細かく刻んで 9 通貨で見る（全部の入り／H1 の TL だけ／それ以外）。② 外す候補を順に 1 つずつ外した時の残り。
import json
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
oc1 = lambda e: ((e['lab'].get('H1') or {}).get('opp') or {}).get('n')
gp = lambda e: e['hs'].get('gap')
R2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['z']:+.1f} | {s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% | {s['dr']:+d}R |"
H = '| 分け方 | 件数 | 2R | たまたま度 z | 元より低い通貨 | 前半・後半 | 外すと増える R |'; HL = '|---|---|---|---|---|---|---|'
o = ['# 20 と 75 の開きの幅、外す候補を順に外した時（9 通貨、全部の入り）', '', '## ① 20 と 75 の開き（H1 の ATR で何個分か）', '']
CUTS = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 99]
for title, base in (('全部の入り', lambda e: True), ('根拠が H1 の TL だけ', lambda e: lt(e) == 'TL だけ（H1）'), ('それ以外（水平線あり・H4/日足の TL）', lambda e: lt(e) != 'TL だけ（H1）')):
    o += [f'### {title}', '', H, HL]
    for a, b in zip(CUTS, CUTS[1:]):
        g = [e for e in AL if base(e) and gp(e) is not None and a <= gp(e) < b]
        s = grade(g) if len(g) >= 50 else None
        if s: o.append(L(f'{a}〜{b if b < 99 else ""}', s))
        elif g: o.append(f"| {a}〜{b if b < 99 else ''} | {len(g)} | {100*R2(g):.0f}% | | | | |")
    o.append('')
    o += ['これ以上を外した時（境をずらす）：', '', '| 境（以上を外す） | 外れる件数 | 外れる所の 2R | z | 元より低い通貨 | 前半・後半 | 外すと増える R |', '|---|---|---|---|---|---|---|']
    for c in (1.5, 2, 2.5, 2.66, 3, 3.5, 4, 5):
        g = [e for e in AL if base(e) and gp(e) is not None and gp(e) >= c]
        if len(g) >= 50: o.append(L(f'{c} 以上', grade(g)))
    o.append('')
# ② 順に外す
STEP = [('1. 20 と 75 の開き 2.66 以上', lambda e: (gp(e) or 0) >= GAP),
        ('2. H1 の調整がまだ 1 本だけ（逆 1波）', lambda e: oc1(e) == 1),
        ('3. H1 自分 5波以上 × ダウ 4H・1時間とも自分の向き', lambda e: e['_f']['H1 の波'] == '5波以上' and e['h4'] == 1 and e['h1'] == 1),
        ('4. 割っていない・伸び率 1.34 以上 × H1 か H4 が 5波以上', lambda e: e['_f']['H4 4波以降の形'] == '割っていない・伸び率 1.34 以上' and (e['_f']['H1 の波'] == '5波以上' or e['_f']['H4 の波'] == '5波以上')),
        ('5. M15 いきなりダブルボトム × H4 推進中', lambda e: e.get('trig') == 'M15 ダブルボトム' and own(e, 'H4').get('ph') == '推進')]
o += ['## ② 外す候補を順に外した時', '', '「その段で外れる」は、前の段で残った入りから新しく外れる分。', '',
      '| 段 | その段で外れる件数 | 外れる所の 2R | 残りの件数 | 残りの 2R | 残り 1 件あたり R | 残りの合計 R |', '|---|---|---|---|---|---|---|']
cur = AL; o.append(f"| 元 | | | {len(cur)} | {100*R2(cur):.0f}% | {tr(cur)/len(cur):+.2f} | {tr(cur):+d}R |")
for nm, f in STEP:
    out = [e for e in cur if f(e)]; cur = [e for e in cur if not f(e)]
    o.append(f"| {nm} | {len(out)} | {100*R2(out):.0f}% | {len(cur)} | {100*R2(cur):.0f}% | {tr(cur)/len(cur):+.2f} | {tr(cur):+d}R |")
o += ['', '### 通貨ごとの残り（2R・件数・1 件あたり R）', '', '| 段 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
cur = AL; o.append('| 元 | ' + ' | '.join(f"{100*R2(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}" for g in [[e for e in cur if e['_s'] == nm] for nm, _ in P]) + ' |')
for nm, f in STEP:
    cur = [e for e in cur if not f(e)]
    o.append(f'| {nm[:2]}まで | ' + ' | '.join(f"{100*R2(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}" for g in [[e for e in cur if e['_s'] == n2] for n2, _ in P]) + ' |')
o += ['', '### 1 つだけ外した時（他は外さない）', '', '| 外すもの | 外れる件数 | 外れる所の 2R | z | 元より低い通貨 | 前半・後半 | 外すと増える R |', '|---|---|---|---|---|---|---|']
for nm, f in STEP: o.append(L(nm, grade([e for e in AL if f(e)])))
open(f'{ER}/results/eu21c/review12.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
