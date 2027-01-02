"""1/2 あなた「候補の 1〜4 番を 1 個ずつ」: 決めた切りの後（rep4grid の K）、H4 押し 4・2・6 波とまとめ。スプ込み 2R。読むだけ。
1 M15 の調整 TL の割れの強さ：rx.m15.ct.brk＝割れた M15 の足の終値が線をどれだけ越えたか（ATR4）。ct なし＝入りの 4 時間前〜入りの間に割れた M15 の調整 TL がない。
2 ダブルボトム（トップ）の入りで、入りの時に M15 の調整 TL からどれだけ離れているか（ct.Rx）× 割れの強さ。
3 推進 TL からの離れ：rx.tlx の Rx（入りの時、推進 TL から入りの向きに何 R 離れていたか、推進 TL が根拠の入りだけ、一番近いもの）。
4 入りのきっかけ（trig）× 根拠が TL か水平線か。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
K, h4n, c, basis = G['K'], G['h4n'], G['c'], G['basis']
WS = ['押し 4波', '押し 2波', '押し 6波']
m15 = lambda e: (e.get('rx') or {}).get('m15') or {}
ct = lambda e: m15(e).get('ct')
def tab(title, rows, note=''):
    o = [f'## {title}', ''] + ([note, ''] if note else []) + ['| 分け | ' + ' | '.join(f'H4 {w}' for w in WS) + ' | まとめ |', '|---' * 5 + '|']
    for t, f in rows:
        o.append(f'| {t} | ' + ' | '.join(c([e for e in K if h4n(e) == w and f(e)]) for w in WS) + f" | {c([e for e in K if h4n(e) in WS and f(e)])} |")
    return o + ['']
out = ['# M15 の入り方（候補 1〜4、決めた切りの後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '']
b = lambda e: (ct(e) or {}).get('brk')
out += tab('1. M15 の調整 TL の割れの強さ（割れた足の終値の越え幅、ATR4）', [
    ('割れた調整 TL なし', lambda e: not ct(e)), ('0〜0.05', lambda e: b(e) is not None and b(e) < 0.05), ('0.05〜0.1', lambda e: b(e) is not None and 0.05 <= b(e) < 0.1),
    ('0.1〜0.2', lambda e: b(e) is not None and 0.1 <= b(e) < 0.2), ('0.2〜0.3', lambda e: b(e) is not None and 0.2 <= b(e) < 0.3), ('0.3 以上', lambda e: b(e) is not None and b(e) >= 0.3),
    ('きっかけが「TL未抜け」', lambda e: 'TL未抜け' in e['trig']), ('きっかけが「TL抜け」', lambda e: 'TL抜け' in e['trig']), ('きっかけに TL の話なし', lambda e: 'TL' not in e['trig'])])
db = lambda e: 'ダブル' in e['trig']
x = lambda e: (ct(e) or {}).get('Rx')
out += tab('2. ダブルボトム（トップ）の入り：入りの時の M15 の調整 TL からの離れ（R）', [
    ('ダブル・調整 TL なし', lambda e: db(e) and not ct(e)), ('ダブル・離れ 0.5R 未満', lambda e: db(e) and x(e) is not None and x(e) < 0.5),
    ('ダブル・0.5〜1R', lambda e: db(e) and x(e) is not None and 0.5 <= x(e) < 1), ('ダブル・1〜1.5R', lambda e: db(e) and x(e) is not None and 1 <= x(e) < 1.5),
    ('ダブル・1.5R 以上', lambda e: db(e) and x(e) is not None and x(e) >= 1.5),
    ('ダブル・離れ 1R 以上 かつ 割れ 0.1 未満（完全に割っているのに割れが弱い）', lambda e: db(e) and x(e) is not None and x(e) >= 1 and b(e) < 0.1),
    ('ダブル・TL未抜け', lambda e: 'TL未抜け→ダブル' in e['trig']), ('ダブル・TL抜け', lambda e: 'TL抜け→ダブル' in e['trig']), ('ダブルだけ（TL の話なし）', lambda e: e['trig'] in ('M15 ダブルボトム', 'M15 ダブルトップ'))],
    '離れ＝入りの値段が、割れた M15 の調整 TL から入りの向きにどれだけ先にあるか（損切り幅 R）。大きい＝線を大きく越えてから入っている。')
tl = lambda e: min([y['Rx'] for y in (e.get('rx') or {}).get('tlx') or [] if y.get('Rx') is not None], default=None)
out += tab('3. 推進 TL からの離れ（推進 TL が根拠の入り、R）', [
    ('0.5R 未満', lambda e: tl(e) is not None and tl(e) < 0.5), ('0.5〜1R', lambda e: tl(e) is not None and 0.5 <= tl(e) < 1), ('1〜1.5R', lambda e: tl(e) is not None and 1 <= tl(e) < 1.5),
    ('1.5〜2R', lambda e: tl(e) is not None and 1.5 <= tl(e) < 2), ('2〜3R', lambda e: tl(e) is not None and 2 <= tl(e) < 3), ('3R 以上', lambda e: tl(e) is not None and tl(e) >= 3),
    ('推進 TL が根拠でない', lambda e: tl(e) is None)])
ist = lambda e: basis(e).startswith('TL')
TR = ['ダウ転換', 'TL抜け→ダウ転換', 'TL未抜け→ダウ転換', 'ダブル', 'TL抜け→ダブル', 'TL未抜け→ダブル']
kind = lambda e: e['trig'].replace('M15 ', '').replace('ボトム', '').replace('トップ', '')
rows = []
for k in TR:
    rows += [(f'{k}・根拠 TL だけ', lambda e, k=k: kind(e) == k and ist(e)), (f'{k}・根拠に水平線', lambda e, k=k: kind(e) == k and not ist(e))]
out += tab('4. 入りのきっかけ × 根拠（TL だけか、水平線が入るか）', rows, 'ダウ転換＝M15 の高値更新（売りは安値更新）で入る。ダブル＝M15 のダブルボトム（トップ）。')
open('results/rep4m15_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
