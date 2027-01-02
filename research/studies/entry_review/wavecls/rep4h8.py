"""1/2 H4 押し 8 波を足し、10 波以上を切った後（決めた切り＋CTMUST＋H4P10CUT）：H4 押し 2・4・6・8 波 × 日足の塊。読むだけ。"""
import runpy, io, contextlib, os, sys
sys.path.insert(0, 'wavecls'); os.environ['H4P10CUT'] = '1'
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ab.py')
import h4p10
K2, h4n, c, COL = G['K2'], G['h4n'], G['c'], G['COL']
K3 = [e for e in K2 if h4p10.keep(e)]
WS = ['押し 2波', '押し 4波', '押し 6波', '押し 8波以上']
out = ['# H4 押し 8 波を足し、10 波以上を切った後（11 通貨、1/2）', '', '決めた切り＋CTMUST＋H4P10CUT。セル＝スプ込み 2R（件数）前半/後半。', '',
       '| H4 の波 | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
for w in WS: out.append(f"| {w.replace('以上', '')} | " + ' | '.join(c([e for e in K3 if h4n(e) == w and f(e)]) for _, f in COL) + ' |')
out.append('| まとめ | ' + ' | '.join(c([e for e in K3 if h4n(e) in WS and f(e)]) for _, f in COL) + ' |')
open('results/rep4h8_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
print('cut', sum(1 for e in K2 if h4p10.hit(e))); h4p10.ON = False; print('flag off keeps all', all(h4p10.keep(e) for e in K2))
