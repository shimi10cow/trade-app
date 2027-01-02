"""1/2 あなた「TL だけの入りは線の時間足（H1・H4・日足）で違うはず。TL と水平線が両方あるなら調整 TL はブレイクしていなくてもいいのか。
H1 の MA（75 の傾きが出始めている）も 1 つの条件として、水平線＋MA があれば調整 TL が割れていなくてもいいのか、などのバリエーションで」:
rep4hzct と同じ 3 分け（H1 のエントリー前の調整 TL：線が引けない／引けたが割れていない／割れた）。
MA＝H1 の 75 が入りの向きに傾いている（h1ma の sl ≥ 0：75 の今−5 本前）。MA ok＝それに加えて 20 が 75 の入りの側。決めた切りの後。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4hzct.py')
with contextlib.redirect_stdout(io.StringIO()): A = runpy.run_path('wavecls/rep4allw.py')
L0, combo, c, h4n, WS, ST = G['L0'], G['combo'], G['c'], G['h4n'], G['WS'], G['ST']
MA = A['MA']; mq = lambda e: MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}
sl = lambda e: (mq(e).get('sl') or -1) >= 0; ok = lambda e: bool(mq(e).get('ok'))
HZ = {'砦', '前の高値', '出入口', '2回止まった', 'ネック'}; H3 = {'砦', '前の高値', '出入口'}; TL = {'TL H1', 'TL H4', 'TL D1'}
ks = lambda e: set(combo(e).split('＋')) - {'調整TL'}
ST3 = ST[:3]
def sec(t, f0, cols=ST3):
    o = [f'## {t}', '', '| H1 の調整 TL | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
    for x, f in cols: o.append(f'| {x} | ' + ' | '.join(c([e for e in L0 if h4n(e) == w and f0(e) and f(e)]) for w in WS) + f" | {c([e for e in L0 if f0(e) and f(e)])} |")
    return o + ['']
out = ['# TL の時間足、水平線・TL・MA の重なり × H1 の調整 TL（決めた切りの後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。MA＝H1 の 75 が入りの向きに傾いている。', '', '# A. TL だけ（水平線なし）：線の時間足ごと', '']
for tf in ('TL H1', 'TL H4', 'TL D1'): out += sec(f'{tf} だけ', lambda e, tf=tf: ks(e) == {tf})
out += sec('TL 2 本以上（時間足の違う TL が重なる）', lambda e: ks(e) <= TL and len(ks(e)) >= 2)
# B: 重なりの数 × 調整 TL
out += ['# B. 調整 TL が割れていない時（引けない・引けたが割れていない）に、ほかの確かめがあればいいか', '',
        '行＝根拠の形と MA。列＝H1 の調整 TL の状態（まとめ：H4 押し 2・4・6 波）。', '',
        '| 根拠の形 | MA | 線が引けない | 引けたが割れていない | 割れた |', '|---|---|---|---|---|']
FM = [('砦・前の高値・出入口だけ（TL なし）', lambda e: ks(e) & H3 and not ks(e) & TL and not ks(e) & {'2回止まった', 'ネック'}),
      ('砦・前の高値・出入口 ＋ TL', lambda e: ks(e) & H3 and ks(e) & TL),
      ('砦・前の高値・出入口 ＋ TL H1', lambda e: ks(e) & H3 and 'TL H1' in ks(e)), ('砦・前の高値・出入口 ＋ TL H4・D1', lambda e: ks(e) & H3 and ks(e) & {'TL H4', 'TL D1'}),
      ('2回止まった・ネック（TL なし）', lambda e: ks(e) & {'2回止まった', 'ネック'} and not ks(e) & TL), ('2回止まった・ネック ＋ TL', lambda e: ks(e) & {'2回止まった', 'ネック'} and ks(e) & TL),
      ('TL だけ（1 本）', lambda e: len(ks(e)) == 1 and ks(e) <= TL)]
for t, f0 in FM:
    for mt, mf in (('MA あり', sl), ('MA なし', lambda e: not sl(e)), ('MA ok（20 も 75 の側）', ok)):
        out.append(f'| {t} | {mt} | ' + ' | '.join(c([e for e in L0 if f0(e) and mf(e) and f(e)]) for _, f in ST3) + ' |')
out += ['', '# C. H4 押し 4 波だけで同じ表', '', '| 根拠の形 | MA | 線が引けない | 引けたが割れていない | 割れた |', '|---|---|---|---|---|']
L4 = [e for e in L0 if h4n(e) == '押し 4波']
for t, f0 in FM:
    for mt, mf in (('MA あり', sl), ('MA なし', lambda e: not sl(e))):
        out.append(f'| {t} | {mt} | ' + ' | '.join(c([e for e in L4 if f0(e) and mf(e) and f(e)]) for _, f in ST3) + ' |')
open('results/rep4tlct_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
