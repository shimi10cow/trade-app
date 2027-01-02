"""1/2 あなた「旗で分けられるものを順に 1 個ずつ。前に試したものも、エッジがある今の土台でもう一回」: 決めた切りの後（rep4grid の K）、H4 押し 4・2・6 波とまとめ。
切りは一方向（何以上・何以下は全部）だけ。各行＝その分けに当たる入りの成績と、それを切った後のまとめ。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, json, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
with contextlib.redirect_stdout(io.StringIO()): Q = runpy.run_path('wavecls/rep4ma.py')
K, h4n, c, basis, n, dn, M, r, yr = G['K'], G['h4n'], G['c'], G['basis'], G['n'], G['dn'], G['M'], G['r'], G['yr']
st = Q['st']
WS = ['押し 4波', '押し 2波', '押し 6波']; L0 = [e for e in K if h4n(e) in WS]
rx = lambda e: e.get('rx') or {}
ct = lambda e: (rx(e).get('m15') or {}).get('ct')
lab = lambda e, tf, s: ((e['lab'].get(tf) or {}).get(s) or {})
g = lambda e, k: (st(e) or {}).get(k)
def ages(e):
    A = [a['days'] for a in rx(e).get('age') or [] if a.get('days') is not None]; return min(A) if A else None
HZ = {}
for e in G['G']['K0'] if 'G' in G and 'K0' in G['G'] else []: pass
def sec(title, rows):
    o = [f'## {title}', '', '| 分け（これに当たる入り） | ' + ' | '.join(f'H4 {w}' for w in WS) + ' | まとめ | 切った後のまとめ |', '|---' * 6 + '|']
    for t, f in rows:
        S = [e for e in L0 if f(e)]
        o.append(f'| {t} | ' + ' | '.join(c([e for e in S if h4n(e) == w]) for w in WS) + f' | {c(S)} | {c([e for e in L0 if not f(e)])} |')
    return o + ['']
num = lambda f, a=None, b=None: (lambda e: f(e) is not None and (a is None or f(e) >= a) and (b is None or f(e) < b))
out = ['# もう一回：旗で分けられるもの（決めた切りの後、11 通貨、1/2）', '', f'土台 {c(L0)}。セル＝スプ込み 2R（件数）前半/後半。とんとん 33.3%。', '']
out += sec('A. H1 の波（前に 7 波以上を切った）', [('H1 4 波以上', num(n, 4)), ('H1 5 波以上', num(n, 5)), ('H1 6 波以上', num(n, 6)), ('H1 数えなし', lambda e: not n(e)),
    ('H1 の TL だけ × H1 4 波以上', lambda e: basis(e) == 'TL H1 だけ' and (n(e) or 0) >= 4)])
out += sec('B. H1 の 20・75（前に開き 3 以上を切った）', [('開き 2 以上', num(lambda e: g(e, 'gap'), 2)), ('開き −1 未満（20 が 75 の逆側）', num(lambda e: g(e, 'gap'), None, -1)),
    ('75 から 4 ATR 以上離れて入り', num(lambda e: g(e, 'd75'), 4)), ('75 の逆側で入り（d75 < 0）', num(lambda e: g(e, 'd75'), None, 0)),
    ('クロスからの伸び 10 ATR 以上', num(lambda e: g(e, 'run'), 10)), ('クロスからの伸び 15 ATR 以上', num(lambda e: g(e, 'run'), 15)),
    ('クロスから 96 時間以上', num(lambda e: g(e, 'hx'), 96)), ('クロスなし', lambda e: g(e, 'hx') is None)])
out += sec('C. ダウの向き・逆向きの数え', [('日足のダウが逆', lambda e: e['d1'] < 0), ('H4 のダウが逆', lambda e: e['h4'] < 0), ('H1 のダウが逆', lambda e: e['h1'] < 0),
    ('日足も H4 もダウが同じ向き', lambda e: e['d1'] > 0 and e['h4'] > 0),
    ('H1 の逆向きの数え 3 波以上', num(lambda e: lab(e, 'H1', 'opp').get('n'), 3)), ('H1 の逆向きの数え 5 波以上', num(lambda e: lab(e, 'H1', 'opp').get('n'), 5)),
    ('H4 の逆向きの数え 3 波以上', num(lambda e: lab(e, 'H4', 'opp').get('n'), 3)), ('週足の入りの向き 3 波以上', num(lambda e: lab(e, 'W1', 'own').get('n'), 3)),
    ('週足の入りの向き 5 波以上', num(lambda e: lab(e, 'W1', 'own').get('n'), 5))])
out += sec('D. 根拠と線', [('根拠の線からの離れ 0.3 ATR 未満（ldx）', num(lambda e: e.get('ldx'), None, 0.3)), ('根拠の線からの離れ 2 ATR 以上', num(lambda e: e.get('ldx'), 2)),
    ('H1 の調整 TL の割れ幅 10 ATR 以上（l3.x、CT1NEW 懸念 1）', lambda e: (e.get('l3') or {}).get('x') is not None and e['l3']['x'] >= 10),
    ('H1 の調整 TL に戻っている（l3.x < 0、懸念 2）', lambda e: (e.get('l3') or {}).get('x') is not None and e['l3']['x'] < 0),
    ('H1 の調整 TL が割れていない（l3 あり・割れなし）', lambda e: (e.get('l3') or {}).get('has') and not e['l3'].get('brok')),
    ('H1 3 波以上 × H1 の調整 TL の割れが根拠（懸念 3）', lambda e: (n(e) or 0) >= 3 and (e.get('l3') or {}).get('brok')),
    ('砦・前の高値などが 60 日以上前（age）', num(ages, 60)), ('砦・前の高値などが 120 日以上前', num(ages, 120)),
    ('M15 の調整 TL から 1.5R 以上先で入り（きっかけ全部）', num(lambda e: (ct(e) or {}).get('Rx'), 1.5)), ('M15 の調整 TL から 1R 以上先で入り', num(lambda e: (ct(e) or {}).get('Rx'), 1))])
out += sec('E. 持ち方・段階', [('同じ時に 3 つ以上持っている（nopen）', num(lambda e: e.get('nopen'), 3)), ('H4 の押しの回数 3 回以上（npull）', num(lambda e: e.get('npull'), 3)),
    ('段階「伸び切り」', lambda e: e.get('stage') == '伸び切り'), ('損切り幅 2 ATR4 以上（Ra4）', num(lambda e: e.get('Ra4'), 2)), ('損切り幅 0.5 ATR4 未満', num(lambda e: e.get('Ra4'), None, 0.5))])
open('results/rep4sweep_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
