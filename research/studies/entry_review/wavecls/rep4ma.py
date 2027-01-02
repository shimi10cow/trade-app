"""1/2 あなた「MA の 20 と 75 の乖離はどうか。トレンド進みすぎているところを切るイメージ」: 土台（H4 押し 4 波、H1 7 波以上・H1 の TL だけの H1 5 波以降を外す、11,034 件）を h1state で分ける。
gap＝H1 の (20−75)（入りの向き、H1 ATR。マイナス＝20 が 75 の逆側）、d75＝入りの値段−75、run＝クロスからの伸び（H1 ATR）、hx＝クロスからの時間。
3 列：全体・H1 の押し（2・4 波）・H1 の推進（1・3 波）。スプ込み 2R、前半〜2014 / 後半 2015〜。読むだけ。"""
import json, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4h1tl.py')
K, r, yr, basis, n = G['K'], G['r'], G['yr'], G['basis'], G['n']
P = G['G']['G']['G']['P']
K = [e for e in K if not (basis(e) == 'TL H1 だけ' and n(e) and n(e) >= 5)]
ST = {}
for s, w, c, ho in P:
    for k, q in json.load(open(f'results/{w}/h1state.json')).items(): ST[(s, k)] = q
st = lambda e: ST.get((e['_s'], f"{e['te']},{e['v']}"))
f = lambda L: f"{round(r(L))}%（{len(L)}）" if len(L) >= 30 else (f"（{round(r(L))}%・{len(L)}）" if L else '—')
hy = lambda L: f"{round(r(L))}/{round(r(K2))}" if False else ''
BOX = [('全体', lambda e: True), ('H1 の押し（2・4 波）', lambda e: n(e) in (2, 4)), ('H1 の推進（1・3 波）', lambda e: n(e) in (1, 3))]
out = ['# 土台（H4 押し 4 波）：H1 の MA 20・75 の開き・伸び（11 通貨、1/2）', '', f'土台 {len(K)} 件。スプ込み 2R（件数）、下の行は 前半〜2014 / 後半 2015〜。', '']
def tab(title, key, bins):
    out.extend([f'## {title}', '', '| 分け | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * (len(BOX) + 1) + '|'])
    for a, b, t in bins:
        cells = []
        for _, g in BOX:
            L = [e for e in K if g(e) and st(e) and st(e).get(key) is not None and a <= st(e)[key] < b]
            h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
            cells.append(f"{f(L)} 前{round(r(h)) if len(h) >= 30 else '—'}・後{round(r(k)) if len(k) >= 30 else '—'}" if L else '—')
        out.append(f'| {t} | ' + ' | '.join(cells) + ' |')
    out.append('')
tab('gap：H1 の 20 と 75 の開き（入りの向き、H1 ATR。マイナス＝20 が 75 の逆側）', 'gap', [(-99, -2, '−2 未満'), (-2, -1, '−2〜−1'), (-1, 0, '−1〜0'), (0, 1, '0〜1'), (1, 2, '1〜2'), (2, 3, '2〜3'), (3, 99, '3 以上')])
tab('d75：入りの値段と H1 の 75 の離れ（入りの向き、H1 ATR）', 'd75', [(-99, -2, '−2 未満'), (-2, 0, '−2〜0'), (0, 2, '0〜2'), (2, 4, '2〜4'), (4, 6, '4〜6'), (6, 99, '6 以上')])
tab('run：H1 の 20 が 75 を越えてからの伸び（H1 ATR、越えていなければ無し）', 'run', [(0, 3, '3 未満'), (3, 6, '3〜6'), (6, 10, '6〜10'), (10, 15, '10〜15'), (15, 999, '15 以上')])
tab('hx：H1 の 20 が 75 を越えてからの時間', 'hx', [(0, 12, '12 時間未満'), (12, 24, '12〜24'), (24, 48, '24〜48'), (48, 96, '48〜96'), (96, 99999, '96 時間以上')])
open('results/rep4ma_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
