# 12/31 review51: あなた「俺が水平線と言ってるのは 4 時間足の出入口・ダブルボトム／トップのネック・H4 の 2 回反発（2回止まった）・H4 の前の高値。それだけでやって」
#  → results/eu21c/review51.md（読むだけ）。水平線＝この 4 つ（どれも H4）。砦は水平線に数えず、別の行。review50 の「ネック＝M15」は間違い（cand_v7 の dbneck は H4 のダブルボトムのネック）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review49.py').read().split("o = ['# 根拠の組み合わせ別")[0]
exec(src)
HZ = ('出入口', 'ダブルボトムのネック', '2回止まった', '前の高値')
hks = lambda e: {g['k'] for g in e['_gx1'] if 'p1' not in g}
def tll(e):
    tf = {g['k'].split()[-1] for g in e['_gx1'] if 'p1' in g}
    return 'なし' if not tf else '日足を含む' if 'D1' in tf else 'H1・H4' if tf == {'H1', 'H4'} else 'H4' if tf == {'H4'} else 'H1'
CT = ['なし', 'H1', 'H4', 'H1・H4', '日足を含む']
ROWS = [('**水平線あり（4 つのどれか）**', lambda e: bool(hks(e) & set(HZ)))] + [(f'　{k} を含む', lambda e, k=k: k in hks(e)) for k in HZ] + \
       [('砦だけ（水平線なし）', lambda e: '砦' in hks(e) and not hks(e) & set(HZ)), ('水平線・砦なし', lambda e: not hks(e))]
def cell(g, a2on):
    if not g: return '—'
    x = [e['r2'] for e in g if e['r2'] is not None]
    return f"{len(g)} 件・{p2(g):.0f}%" + (f"・{np.mean(x):+.2f}" if a2on and x else '')
o = ['# 根拠の組み合わせ別（水平線＝H4 の出入口・ネック・2回止まった・前の高値。砦は別）', '',
     '触れた後に届いた線も入れた根拠、カット 1・2 の後。「〜を含む」の行は重なりあり（1 件に 2 つあれば両方に数える）。各欄：件数・2R・（枝だけ）A2 の 1 件あたり。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True)):
    for sn, base in (('土台', lambda e: True), ('枝', lambda e: e['ma'].get('x') and e['pbn'] >= 2)):
        G = [e for e in L2 if f(e) and base(e) and keep(e, '1')]
        o += [f'## {lab}・{sn}（{len(G)} 件・2R {p2(G):.0f}%）', '', '| 水平線 ＼ TL | ' + ' | '.join('TL ' + c for c in CT) + ' | 合計 |', '|---' * (len(CT) + 2) + '|']
        for r, rf in ROWS:
            o.append(f"| {r} | " + ' | '.join(cell([e for e in G if rf(e) and tll(e) == c], sn == '枝') for c in CT) + f" | {cell([e for e in G if rf(e)], sn == '枝')} |")
        o.append('')
open(f'{ER}/results/eu21c/review51.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
