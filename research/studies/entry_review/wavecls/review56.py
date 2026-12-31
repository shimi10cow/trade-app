# 12/31 review56: あなた「5 回目以上の解像度を上げて（6・7・8 回目…）。1 回目も入れたい、水平線だけなら入れる価値ある？ H1 の波と組み合わせても」
#  → results/eu21c/review56.md（読むだけ）。土台 × H1 MA クロス済み、カット 1・2 の後。水平線＝H4 の 5 つ。押し 1 回目は A2 なし（2R だけ）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review55.py').read().split("o = ['# H1 の押しの回数")[0]
exec(src)
o = ['# 押しの回数をもっと細かく ＋ H1 の波（土台 × H1 MA クロス済み、カット 1・2 の後）', '', '各欄：件数・2R・（A2 がある時）1 件 R。押し 1 回目は A2 を計算していない。', '']
def c(g):
    if not g: return '—'
    x = [e['r2'] for e in g if e['r2'] is not None]
    return f"{len(g)}・{p2(g):.0f}%" + (f"・{np.mean(x):+.2f}" if x else '')
GR = [('水平線 ＋ TL', lambda e: hz(e) and tl(e)), ('水平線だけ', lambda e: hz(e) and not tl(e)), ('TL だけ', lambda e: tl(e) and not hz(e)), ('全部', lambda e: True)]
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True)):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1')]
    o += [f'## {lab}：押しの回数', '', '| 押し | ' + ' | '.join(g for g, _ in GR) + ' | 全部の合計 R・DD |', '|---' * (len(GR) + 2) + '|']
    for pn, pf in [(f'{k} 回目', lambda e, k=k: e['pbn'] == k) for k in range(1, 9)] + [('9 回目以上', lambda e: e['pbn'] >= 9)]:
        g = [e for e in M if pf(e)]; s = st(g)
        o.append(f"| {pn} | " + ' | '.join(c([e for e in g if gf(e)]) for _, gf in GR) + f" | {f'{s[1]:+.0f}R・{s[3]:.0f}R' if s else '—'} |")
    o.append('')
    WV = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']
    for pn, pf in (('押し 1 回目', lambda e: e['pbn'] == 1), ('押し 2〜4 回目（比べる用）', lambda e: 2 <= e['pbn'] <= 4), ('押し 5 回目以上（比べる用）', lambda e: e['pbn'] >= 5)):
        g = [e for e in M if pf(e)]
        o += [f'## {lab}：{pn} × H1 の波', '', '| H1 の波 | ' + ' | '.join(g for g, _ in GR) + ' |', '|---' * (len(GR) + 1) + '|']
        for w in sorted({e['_f'].get('H1 の波') for e in g}, key=lambda x: WV.index(x) if x in WV else 9):
            o.append(f"| {w} | " + ' | '.join(c([e for e in g if e['_f'].get('H1 の波') == w and gf(e)]) for _, gf in GR) + ' |')
        o.append('')
open(f'{ER}/results/eu21c/review56.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
