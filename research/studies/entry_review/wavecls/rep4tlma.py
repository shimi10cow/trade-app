"""1/2 あなた「TL だけの入りで、引けたが割れていない × MA あり・なしを線ごとに。H1 の TL なら MA は関係ないかも」: rep4tlct と同じ定義。決めた切りの後。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4tlct.py')
L0, c, h4n, WS, ks, sl, ST3 = G['L0'], G['c'], G['h4n'], G['WS'], G['ks'], G['sl'], G['ST3']
out = ['# TL だけの入り：線の時間足 × H1 の調整 TL × MA（決めた切りの後、11 通貨、1/2）', '', 'MA＝H1 の 75 が入りの向きに傾いている。セル＝スプ込み 2R（件数）前半/後半。', '']
for tf in ('TL H1', 'TL H4', 'TL D1'):
    out += [f'## {tf} だけ', '', '| H1 の調整 TL | MA | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|---|']
    for x, f in ST3:
        for mt, mf in (('あり', sl), ('なし', lambda e: not sl(e))):
            F = lambda e: ks(e) == {tf} and f(e) and mf(e)
            out.append(f'| {x} | {mt} | ' + ' | '.join(c([e for e in L0 if h4n(e) == w and F(e)]) for w in WS) + f' | {c([e for e in L0 if F(e)])} |')
    out.append('')
open('results/rep4tlma_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
