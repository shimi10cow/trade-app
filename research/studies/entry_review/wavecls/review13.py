# 12/31 review13: あなた「（1 番は 2 段目の形）第一候補にしていい。トータルして思うのは根拠が薄い所、H1 の TL だけとか、そもそも TL だけとか。どっちかというと水平線の方が効いてるイメージ。もうちょっと模索してから、なければこれでいく」
#  → results/eu21c/review13.md（読むだけ）。9 通貨・全部の入りを、根拠の線で分ける：線の種類・水平線の種類・TL の足・線の本数・一番近い線。開き・H1 の調整 1 本目との組み合わせも。
import json, collections
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
K = lambda e: e.get('kinds') or []
HZ = lambda e: [k for k in K(e) if not k.startswith('推進TL')]
TL = lambda e: [k for k in K(e) if k.startswith('推進TL')]
gp = lambda e: e['hs'].get('gap') or 0
oc1 = lambda e: ((e['lab'].get('H1') or {}).get('opp') or {}).get('n')
L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['z']:+.1f} | {s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% | {-s['dr']/s['n']:+.2f} |"
H = '| 分け方 | 件数 | 2R | たまたま度 z | 元より低い通貨 | 前半・後半 | 1 件あたり R |'; HL = '|---|---|---|---|---|---|---|'
def tab(title, groups):
    o = [f'## {title}', '', H, HL]
    for nm, f in groups:
        g = [e for e in AL if f(e)]
        if len(g) >= 50: o.append(L(nm, grade(g)))
        elif g: o.append(f"| {nm} | {len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g):.0f}% | | | | |")
    return o + ['']
hzk = sorted({k for e in AL for k in HZ(e)}); tlk = sorted({k for e in AL for k in TL(e)})
o = ['# 根拠の線で分ける（9 通貨、全部の入り）', '', f"元：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%。「1 件あたり R」は 2R で +2、届かなければ −1 の目安。", '']
o += tab('線の種類（入った時の根拠全部で）', [(k, lambda e, k=k: lt(e) == k) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')])
o += tab('水平線があるか・どの水平線か（重なりあり）', [('水平線あり', lambda e: bool(HZ(e))), ('水平線なし（TL だけ）', lambda e: not HZ(e))] + [(f'水平線：{k}', lambda e, k=k: k in K(e)) for k in hzk])
o += tab('TL の足（重なりあり）', [(k, lambda e, k=k: k in K(e)) for k in tlk])
o += tab('線の本数', [('1 本', lambda e: len(K(e)) == 1), ('2 本', lambda e: len(K(e)) == 2), ('3 本以上', lambda e: len(K(e)) >= 3)])
o += tab('一番近い線', [(k, lambda e, k=k: str(e.get('gnear')) == k) for k in sorted({str(e.get('gnear')) for e in AL})])
o += tab('水平線の種類だけで入った時（TL なし・水平線 1 種類）', [(k, lambda e, k=k: HZ(e) == [k] and not TL(e)) for k in hzk])
o += tab('線の種類 × 開き 2.66 以上', [(f'{k} × 開き 2.66 以上', lambda e, k=k: lt(e) == k and gp(e) >= GAP) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')]
         + [(f'{k} × 開き 2.66 未満', lambda e, k=k: lt(e) == k and gp(e) < GAP) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')])
o += tab('線の種類 × H1 の調整がまだ 1 本だけ', [(f'{k} × 調整 1 本だけ', lambda e, k=k: lt(e) == k and oc1(e) == 1) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')])
open(f'{ER}/results/eu21c/review13.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
