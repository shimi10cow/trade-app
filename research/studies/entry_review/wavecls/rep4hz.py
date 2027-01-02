"""1/2 あなた「水平線での M15 の割れの旗と、水平線を越える時の上昇（どれだけの時間・勢いでブレイクしてきたか）で変わるか」: 土台（4,981 件）で根拠に前の高値・出入口がある入りを
hzr（HZREC：H4 の足で水平線を越えた時の bx＝越え幅、up＝越える前の上げ幅、nb＝上げにかかった H4 の本数。ATR4）で分ける。重なっていた入りの hzr も使う。
M15 の越え幅（rx.m15.nk.a4x＝入りの M15 がネック・出入口をどれだけ越えたか、ATR4）は水平線が根拠の入り全部で。スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4score.py')
B, s3, r, yr, n, ev, cell, BOX, ka = G['B'], G['s3'], G['r'], G['yr'], G['n'], G['ev'], G['cell'], G['BOX'], G['ka']
HZ = {}
for e in s3:
    if e.get('hzr') and e['hzr'].get('found'): HZ.setdefault((e['_s'], e['te'], e['v']), e['hzr'])
hz = lambda e: HZ.get((e['_s'], e['te'], e['v']))
H = [e for e in B if hz(e)]; HA = [e for e in B if any(not k.startswith('推進TL') for k in ka(e))]
out = ['# 土台：水平線の越え方（11 通貨、1/2）', '', f'土台 {len(B)} 件。前の高値・出入口が根拠で越え方の記録がある入り {len(H)} 件・{r(H):.1f}%。水平線が根拠の入り {len(HA)} 件・{r(HA):.1f}%。', '']
def tab(title, L0, key, bins):
    global out
    out += [f'## {title}', '', '| 分け | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
    for a, b, t in bins:
        L = [e for e in L0 if key(e) is not None and a <= key(e) < b]
        out.append(f'| {t} | ' + ' | '.join(cell([e for e in L if bf(e)]) for _, bf in BOX) + ' |')
    out.append('')
tab('H4 の終値で水平線を越えた幅（bx、ATR4）', H, lambda e: hz(e)['bx'], [(0, 0.2, '0.2 未満'), (0.2, 0.5, '0.2〜0.5'), (0.5, 1, '0.5〜1'), (1, 99, '1 以上')])
tab('越える前の上げ幅（up、ATR4）', H, lambda e: hz(e)['up'], [(0, 1.5, '1.5 未満'), (1.5, 3, '1.5〜3'), (3, 5, '3〜5'), (5, 99, '5 以上')])
tab('上げにかかった H4 の本数（nb）', H, lambda e: hz(e)['nb'], [(0, 3, '0〜2 本（一気に）'), (3, 7, '3〜6 本'), (7, 13, '7〜12 本'), (13, 999, '13 本以上（ゆっくり）')])
tab('上げの勢い（up ÷ nb、1 本あたり ATR4）', H, lambda e: hz(e)['up'] / max(1, hz(e)['nb']), [(0, 0.3, '0.3 未満（ゆっくり）'), (0.3, 0.6, '0.3〜0.6'), (0.6, 1, '0.6〜1'), (1, 99, '1 以上（一気に）')])
m15 = lambda e: ((e.get('rx') or {}).get('m15') or {}).get('nk', {}).get('a4x') if isinstance(((e.get('rx') or {}).get('m15') or {}).get('nk'), dict) else None
tab('M15 がネック・出入口を越えた幅（水平線が根拠の入り、ATR4）', HA, m15, [(-99, 0.1, '0.1 未満'), (0.1, 0.25, '0.1〜0.25'), (0.25, 0.5, '0.25〜0.5'), (0.5, 1, '0.5〜1'), (1, 99, '1 以上')])
tab('M15 がネック・出入口を越えた幅（全部の入り、ATR4）', B, m15, [(-99, 0.1, '0.1 未満'), (0.1, 0.25, '0.1〜0.25'), (0.25, 0.5, '0.25〜0.5'), (0.5, 1, '0.5〜1'), (1, 99, '1 以上')])
open('results/rep4hz_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
