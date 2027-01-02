"""1/2 あなた「遅れた入り＝トレンドが走った後の入り、H1 の 4 波以降・5 波以降での入りという意味」: H4 押し 4 波・H1 7 波以上を外した入りを、根拠ごとに H1 の波で分ける。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4gap.py')
K, r, yr, basis = G['K'], G['r'], G['yr'], G['basis']
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else (f"（{round(r(L))}%）" if L else '—')
n = lambda e: (((e.get('lab') or {}).get('H1') or {}).get('own') or {}).get('n')
B = ('TL H1 だけ', '水平線だけ', 'TL H4 だけ', 'TL D1 だけ', 'TL 2 つ以上', '水平線 ＋ TL')
R = [('1〜3 波', lambda k: k is not None and k <= 3), ('4 波', lambda k: k == 4), ('5 波', lambda k: k == 5), ('6 波', lambda k: k == 6), ('4 波以降（4〜6）', lambda k: k is not None and 4 <= k <= 6), ('5 波以降（5〜6）', lambda k: k is not None and 5 <= k <= 6)]
out = ['# H4 押し 4 波：根拠 × H1 の波（11 通貨、1/2）', '', 'H1 の 7 波以上は外した。スプ込み 2R、件数。前半〜2014 / 後半 2015〜。（　）は 30 件未満。', '', '| H1 の波 | ' + ' | '.join(B) + ' |', '|---' * (len(B) + 1) + '|']
for t, g in R:
    cells = []
    for b in B:
        L = [e for e in K if basis(e) == b and g(n(e))]
        cells.append(f"{f(L)}（{len(L)}）前{f([e for e in L if yr(e['te']) <= 2014])}・後{f([e for e in L if yr(e['te']) > 2014])}" if L else '—')
    out.append(f'| {t} | ' + ' | '.join(cells) + ' |')
open('results/rep4h1tl_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
