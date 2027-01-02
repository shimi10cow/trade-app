"""1/2 あなた「水平線全部（砦・前の高値・出入口・2回止まった・ネック）それぞれで、調整 TL の割れなし・割れあり・割れなしを切った後（その根拠の中で）。
TL が引けない入りは考えずに入る、で合っているか」: H1 のエントリー前の調整 TL（l3）を 3 つに分ける：線が引けない（has なし）／引けたが割れていない／引けて割れた。
決めた切りの後、その水平線を根拠に含む入り。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4basis.py')
L0, combo, c, h4n, WS = G['L0'], G['combo'], G['c'], G['h4n'], G['WS']
l3 = lambda e: e.get('l3') or {}
ST = [('線が引けない', lambda e: not l3(e).get('has')), ('引けたが割れていない', lambda e: l3(e).get('has') and not l3(e).get('brok')), ('引けて割れた', lambda e: l3(e).get('brok')),
      ('**割れていないを切った後**（引けない＋割れた）', lambda e: not (l3(e).get('has') and not l3(e).get('brok'))), ('この根拠の全部', lambda e: True)]
out = ['# 水平線の根拠ごと × H1 の調整 TL（決めた切りの後、11 通貨、1/2）', '', 'その水平線を根拠に含む入り（ほかの根拠と重なる入りも含む）。調整 TL＝H1 のエントリー前の調整 TL。セル＝スプ込み 2R（件数）前半/後半。', '']
for k in ['砦', '前の高値', '出入口', '2回止まった', 'ネック', '水平線なし（TL だけ）']:
    f0 = (lambda e: not ({'砦', '前の高値', '出入口', '2回止まった', 'ネック'} & set(combo(e).split('＋')))) if k.startswith('水平線なし') else (lambda e, k=k: k in combo(e).split('＋'))
    out += [f'## {k}', '', '| H1 の調整 TL | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ |', '|---|---|---|---|---|']
    for t, f in ST:
        out.append(f'| {t} | ' + ' | '.join(c([e for e in L0 if h4n(e) == w and f0(e) and f(e)]) for w in WS) + f" | {c([e for e in L0 if f0(e) and f(e)])} |")
    out.append('')
open('results/rep4hzct_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
