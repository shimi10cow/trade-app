"""1/2 あなた「この見方（全体＋日足の塊の列）でどこに効くか見えるようにして、条件を入れていく。H4 の波ごとに」:
決めた切り（土台の切り＋線の切り 2R＋日足の奇数 5 以上・偶数 10 以上）の後で、H4 押し 2・4・6 波それぞれ、条件ごとの行 × 列（全体・日足 1・2・3・4・6〜8 波）。
セル＝スプ込み 2R の割合（件数）前半・後半。30 件未満は件数だけ。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4d1g.py')
K, h4n, dn = G['K'], G['h4n'], G['dn']
with contextlib.redirect_stdout(io.StringIO()): Q = runpy.run_path('wavecls/rep4post.py')
basis, n, M, r, yr = Q['basis'], Q['n'], Q['M'], Q['r'], Q['yr']
def c(L):
    if len(L) < 30: return f'（{len(L)}）' if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"**{r(L):.0f}%**（{len(L)}）{r(h) or 0:.0f}/{r(k) or 0:.0f}"
COL = [('全体', lambda e: True), ('日足 1', lambda e: dn(e) == 1), ('日足 2', lambda e: dn(e) == 2), ('日足 3', lambda e: dn(e) == 3), ('日足 4', lambda e: dn(e) == 4), ('日足 6〜8', lambda e: dn(e) in (6, 8))]
ROW = [('全部', lambda e: True), ('H1 の MA ok', M), ('H1 の MA ok でない', lambda e: not M(e)),
       ('H1 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 4 波以降', lambda e: (n(e) or 0) >= 4), ('H1 数えなし', lambda e: not n(e))]
BS = ['TL H1 だけ', 'TL H4 だけ', 'TL D1 だけ', '水平線だけ', '水平線 ＋ TL', 'TL 2 つ以上']
ROW += [(f'根拠：{b}', lambda e, b=b: basis(e) == b) for b in BS]
ROW += [('根拠：H1 の TL が入っていない', lambda e: basis(e) != 'TL H1 だけ')]
out = ['# H4 の押しの波ごと：条件 × 日足の塊（決めた切りの後、11 通貨、1/2）', '', 'セル＝スプ込み 2R の割合（件数）前半/後半の割合。とんとん＝33.3%。30 件未満は件数だけ。', '']
for w in ('押し 4波', '押し 2波', '押し 6波'):
    L = [e for e in K if h4n(e) == w]
    out += [f'## H4 {w}', '', '| 条件 | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
    for t, f in ROW:
        out.append(f'| {t} | ' + ' | '.join(c([e for e in L if f(e) and cf(e)]) for _, cf in COL) + ' |')
    out.append('')
open('results/rep4grid_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
