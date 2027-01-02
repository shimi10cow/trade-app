"""1/2 あなた「H4 押し 4 波から。まず 1 波の高値を越えてきているか（4 波が 1 波の終わりを割っていないか）がキー。あと 4 波の特徴（H1 の波、H1 の推進 TL）から外した方がいいもの」:
決めた切りの後の H4 押し 4 波（2,715 件）。labels.json の ew.H4.own：b1＝4 波の安値（買い）が 1 波の高値を割っている、b1x＝割れ幅（H4 ATR、プラス＝割った）、
w1・w3＝1 波・3 波の長さ（H4 ATR）、r31＝3 波 ÷ 1 波。列＝全体・日足の塊。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
with contextlib.redirect_stdout(io.StringIO()): A = runpy.run_path('wavecls/rep4allw.py')
K, h4n, c, basis, n, M, COL = G['K'], G['h4n'], G['c'], G['basis'], G['n'], G['M'], G['COL']
EW = {}
for s, w, cst, ho in A['P']:
    for x in json.load(open(f'results/{w}/labels.json')): EW[(s, x['te'], x['v'])] = ((x.get('ew') or {}).get('H4') or {}).get('own') or {}
q = lambda e: EW.get((e['_s'], e['te'], e['v']), {})
L = [e for e in K if h4n(e) == '押し 4波']
num = lambda k, a=None, b=None: (lambda e: q(e).get(k) is not None and (a is None or q(e)[k] >= a) and (b is None or q(e)[k] < b))
def sec(t, rows):
    o = [f'## {t}', '', '| 分け | ' + ' | '.join(x for x, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
    for x, f in rows: o.append(f'| {x} | ' + ' | '.join(c([e for e in L if f(e) and cf(e)]) for _, cf in COL) + ' |')
    return o + ['']
out = ['# H4 押し 4 波の特徴（決めた切りの後、11 通貨、1/2）', '', f'H4 押し 4 波 {c(L)}。セル＝スプ込み 2R（件数）前半/後半。', '']
out += sec('1. 4 波が 1 波の終わり（買いなら 1 波の高値）を割っているか', [
    ('割っていない（1 波の高値の上で止まっている）', lambda e: q(e).get('b1') is False), ('割っている', lambda e: q(e).get('b1') is True), ('記録なし', lambda e: q(e).get('b1') is None),
    ('割っていない・残り 0.5 ATR 未満（すぐ上）', lambda e: q(e).get('b1') is False and -q(e)['b1x'] < 0.5), ('割っていない・残り 0.5 ATR 以上', lambda e: q(e).get('b1') is False and -q(e)['b1x'] >= 0.5),
    ('割れ幅 0.5 ATR 未満', lambda e: q(e).get('b1') is True and q(e)['b1x'] < 0.5), ('割れ幅 0.5〜1 ATR', lambda e: q(e).get('b1') is True and 0.5 <= q(e)['b1x'] < 1),
    ('割れ幅 1〜2 ATR', lambda e: q(e).get('b1') is True and 1 <= q(e)['b1x'] < 2), ('割れ幅 2 ATR 以上', lambda e: q(e).get('b1') is True and q(e)['b1x'] >= 2)])
out += sec('2. 3 波の伸び（3 波 ÷ 1 波）', [('1 未満（3 波が 1 波より短い）', num('r31', None, 1)), ('1〜1.6', num('r31', 1, 1.6)), ('1.6〜2.6', num('r31', 1.6, 2.6)), ('2.6 以上', num('r31', 2.6)), ('記録なし', lambda e: q(e).get('r31') is None)])
out += sec('3. 3 波の長さ（H4 ATR）', [('3 未満', num('w3', None, 3)), ('3〜6', num('w3', 3, 6)), ('6〜10', num('w3', 6, 10)), ('10 以上', num('w3', 10))])
out += sec('4. H1 の波 × H1 の推進 TL', [('H1 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 4〜6 波', lambda e: (n(e) or 0) >= 4), ('H1 数えなし', lambda e: not n(e)),
    ('根拠 TL H1 だけ × H1 1〜3 波', lambda e: basis(e) == 'TL H1 だけ' and n(e) in (1, 2, 3)), ('根拠 TL H1 だけ × H1 4〜6 波', lambda e: basis(e) == 'TL H1 だけ' and (n(e) or 0) >= 4),
    ('根拠 TL H1 だけ × H1 数えなし', lambda e: basis(e) == 'TL H1 だけ' and not n(e)), ('根拠に H1 の TL なし', lambda e: basis(e) != 'TL H1 だけ')])
open('results/rep4w4_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
