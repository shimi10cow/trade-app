"""1/2 A＋B（CTMUST）を入れた後の H4 押し 2・4・6 波 × 日足の塊。決めた切り＋CTMUST。読むだけ。"""
import runpy, io, contextlib, os, sys
sys.path.insert(0, 'wavecls'); os.environ['CTMUST'] = '1'
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
with contextlib.redirect_stdout(io.StringIO()): A = runpy.run_path('wavecls/rep4allw.py')
import ctmust; ctmust.setup(A['ALL'], A['MA'])
K, h4n, c, COL = G['K'], G['h4n'], G['c'], G['COL']
K2 = [e for e in K if ctmust.keep(e)]
WS = ['押し 4波', '押し 2波', '押し 6波']
out = ['# A＋B（CTMUST）を入れた後：H4 の波 × 日足の塊（11 通貨、1/2）', '', '決めた切り＋CTMUST。セル＝スプ込み 2R（件数）前半/後半。', '',
       '| H4 の波 | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
for w in WS: out.append(f'| 押し {w[3:]} | ' + ' | '.join(c([e for e in K2 if h4n(e) == w and f(e)]) for _, f in COL) + ' |')
out.append('| まとめ | ' + ' | '.join(c([e for e in K2 if h4n(e) in WS and f(e)]) for _, f in COL) + ' |')
open('results/rep4ab_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
