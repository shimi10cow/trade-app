# 12/31 review55: あなた「H1 の押しの回数はおもろい。4 回目でも水平線が効いてるなら見たい。1 つ目の押しも見たい（TL で 1 つ目は少ないから水平線メイン）。日足 5 波以上を外すのはありかも」
#  → results/eu21c/review55.md（読むだけ）。土台 × H1 MA クロス済み（枝の押し 2 回目以上の条件を外した）、カット 1・2 の後。押しの回数 × 根拠（水平線＝H4 の 5 つ）。
#  押し 1 回目は A2 を計算していない（2R の割合だけ）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review53.py').read().split("o = ['# 根拠の組み合わせ別の DD")[0]
exec(src)
PB = [('1 回目', lambda e: e['pbn'] == 1), ('2 回目', lambda e: e['pbn'] == 2), ('3 回目', lambda e: e['pbn'] == 3), ('4 回目', lambda e: e['pbn'] == 4), ('5 回目以上', lambda e: e['pbn'] >= 5), ('2 回目以上（今の枝）', lambda e: e['pbn'] >= 2)]
GR = [('水平線 ＋ TL', lambda e: hz(e) and tl(e)), ('水平線だけ', lambda e: hz(e) and not tl(e)), ('TL だけ', lambda e: tl(e) and not hz(e)), ('全部', lambda e: True)]
def row(nm, g):
    s = st(g); h = lambda x: f"{p2(x):.0f}%" if x else '—'
    a = f" | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f}" if s else ' | — | — | — | —'
    return f"| {nm} | {len(g)} | {h(g)} | {h([e for e in g if e['yr'] <= 2014])}・{h([e for e in g if e['yr'] > 2014])}{a} |"
o = ['# H1 の押しの回数 × 根拠（土台 × H1 MA クロス済み、カット 1・2 の後）', '', '水平線＝H4 の 5 つ（出入口・ネック・2回止まった・前の高値・砦）。押し 1 回目は A2 を計算していないので 2R の割合だけ。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨（A2 は AUDUSD を除く）', lambda e: True)):
    for dn, d in (('', lambda e: True), ('・日足 5 波以上を外す', lambda e: e['_f'].get('日足の波') != '5波以上')):
        M = [e for e in L2 if f(e) and d(e) and e['ma'].get('x') and keep(e, '1')]
        o += [f'## {lab}{dn}', '', '| 押し・根拠 | 件数 | 2R | 前半・後半 | A2 合計 | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
        for pn, pf in PB:
            for gn, gf in GR: o.append(row(f"{'**' + pn + '**' if gn == '全部' else '　'}{'' if gn == '全部' else gn}", [e for e in M if pf(e) and gf(e)]))
        o.append('')
open(f'{ER}/results/eu21c/review55.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
