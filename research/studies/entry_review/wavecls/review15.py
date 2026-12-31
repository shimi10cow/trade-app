# 12/31 review15: あなた「（G3 のチャートを見て）長期の推進途中やったらなしではないくらいのイメージ。押しの回数は？どんな感じ？あと D1 や H4 のエリアの違いに差ある？」
#  → results/eu21c/review15.md（読むだけ）。H1 の TL だけ × 開き 3 以上（9 通貨・全部の入り 1642 件）を、押しの回数・日足と H4 の波と段階で分ける。比べとして、それ以外の入り（残る方）も同じ分け方で出す。
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
G3 = lambda e: lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= 3
OUT = [e for e in AL if G3(e)]; KEEP = [e for e in AL if not G3(e)]
d1ph = lambda e: own(e, 'D1').get('ph') or '数えなし'
F = {'押しの回数（H1 の 20・75 クロス後）': lambda e: e['_f']['押し'],
     '日足の段階': d1ph, '日足の波': lambda e: e['_f']['日足の波'],
     'H4 の段階': lambda e: e['_f']['H4 の段階'], 'H4 の波': lambda e: e['_f']['H4 の波'],
     '日足の段階 × H4 の段階': lambda e: f"日足 {d1ph(e)} × H4 {e['_f']['H4 の段階']}",
     'H4 の段階 × 押しの回数': lambda e: f"H4 {e['_f']['H4 の段階']} × {e['_f']['押し']}",
     '日足の段階 × 押しの回数': lambda e: f"日足 {d1ph(e)} × {e['_f']['押し']}"}
s2 = lambda g: f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）" if g else '—'
def zz(g):
    s = grade(g) if len(g) >= 30 else None
    return f"{s['z']:+.1f}・{s['dn']}/{s['cnt']}・{100*s['ra']:.0f}%/{100*s['rb']:.0f}%" if s else ''
o = ['# H1 の TL だけ × 開き 3 以上を、押しの回数・日足と H4 の場所で分ける（9 通貨、全部の入り）', '',
     f"外れる入り {s2(OUT)}・残る入り {s2(KEEP)}。たまたま度 z は各通貨の全体（33% 前後）と比べた値、「元より低い通貨」は 10 件以上ある通貨のうち全体より低い数、前半（〜2014）／後半。", '']
for nm, f in F.items():
    o += [f'## {nm}', '', '| 分け方 | 外れる入りの 2R（件数） | z・元より低い通貨・前半/後半 | 1 件あたり R | 残る入りの 2R（件数） |', '|---|---|---|---|---|']
    vs = sorted({f(e) for e in AL})
    for v in vs:
        a = [e for e in OUT if f(e) == v]; b = [e for e in KEEP if f(e) == v]
        if len(a) < 20: continue
        o.append(f"| {v} | {s2(a)} | {zz(a)} | {tr(a)/len(a):+.2f} | {s2(b)} |")
    o.append('')
open(f'{ER}/results/eu21c/review15.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
