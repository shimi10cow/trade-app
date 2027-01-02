"""1/2 あなた「日足 3 波の時だけ条件を 1 個足す。そうなった時どうか。あと波ごとの通貨の成績」: 決めた切り＋CTMUST の後。
1) 日足 3 波の中で、条件（理屈のあるもの）に当たる／当たらない。2) 条件を 1 つ足した後の全体。3) 通貨 × H4 の波。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, os, sys, json, collections
sys.path.insert(0, 'wavecls'); os.environ['CTMUST'] = '1'
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ab.py')
with contextlib.redirect_stdout(io.StringIO()): B = runpy.run_path('wavecls/rep4basis.py')
K2, h4n, c, dn = G['K2'], G['h4n'], G['c'], G['G']['dn'] if 'dn' not in G else G['dn']
Q = G['G']; basis, n, M, r, yr = Q['basis'], Q['n'], Q['M'], Q['r'], Q['yr']
A = G['A']; combo = B['combo']
EW = {}
for s, w, cst, ho in A['P']:
    for x in json.load(open(f'results/{w}/labels.json')): EW[(s, x['te'], x['v'])] = ((x.get('ew') or {}).get('H4') or {}).get('own') or {}
q = lambda e: EW.get((e['_s'], e['te'], e['v']), {})
MA = A['MA']; sl = lambda e: ((MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}).get('sl') or -1) >= 0
WS = ['押し 4波', '押し 2波', '押し 6波']
D3 = lambda e: dn(e) == 3
CND = [('H1 の MA ok（20 が 75 の側・75 が傾く）', M), ('H1 の 75 が入りの向きに傾く', sl), ('H1 の数えがある', lambda e: bool(n(e))), ('H1 1〜3 波', lambda e: n(e) in (1, 2, 3)),
       ('根拠が TL H4 だけではない', lambda e: combo(e).replace('＋調整TL', '') != 'TL H4'), ('4 波が 1 波の終わりを 2 ATR 以上割っていない', lambda e: not (q(e).get('b1') and q(e)['b1x'] >= 2)),
       ('3 波が 1 波の 2.6 倍未満', lambda e: (q(e).get('r31') or 0) < 2.6), ('H1 の調整 TL が割れた', lambda e: bool((e.get('l3') or {}).get('brok'))),
       ('日足のダウが入りの向き', lambda e: e['d1'] > 0), ('H4 のダウが入りの向き', lambda e: e['h4'] > 0)]
out = ['# 日足 3 波に条件を 1 つ足す（決めた切り＋CTMUST の後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '',
       '## 1. 日足 3 波の中：条件に当たる（残す）／当たらない（切る）', '', '| 条件（日足 3 波の時だけ必要にする） | 残る：H4 押し 4 波 | 2 波 | 6 波 | まとめ | 切られる：まとめ | 足した後の全体（全部の日足） |', '|---|---|---|---|---|---|---|']
L = [e for e in K2 if h4n(e) in WS]
for t, f in CND:
    keep = [e for e in L if D3(e) and f(e)]; cut = [e for e in L if D3(e) and not f(e)]
    out.append(f'| {t} | ' + ' | '.join(c([e for e in keep if h4n(e) == w]) for w in WS) + f' | {c(keep)} | {c(cut)} | {c([e for e in L if not (D3(e) and not f(e))])} |')
out.append(f"| 参考：日足 3 波を全部切る | — | — | — | — | {c([e for e in L if D3(e)])} | {c([e for e in L if not D3(e)])} |")
# 3. 通貨 × H4 の波
def yy(X):
    Y = collections.defaultdict(list)
    for e in X: Y[yr(e['te'])].append(e)
    return f"{sum(1 for y in Y if 3 * r(Y[y]) / 100 - 1 > 0)}/{len(Y)}"
out += ['', '## 2. 通貨 × H4 の波（決めた切り＋CTMUST の後、日足 3 波の条件はまだ足していない）', '', '| 通貨 | H4 押し 4 波 | H4 押し 2 波 | H4 押し 6 波 | まとめ | プラスの年 |', '|---|---|---|---|---|---|']
for s in sorted({e['_s'] for e in L}, key=lambda s: -r([e for e in L if e['_s'] == s])):
    X = [e for e in L if e['_s'] == s]; out.append(f'| {s} | ' + ' | '.join(c([e for e in X if h4n(e) == w]) for w in WS) + f' | {c(X)} | {yy(X)} |')
out.append('| **全部** | ' + ' | '.join(c([e for e in L if h4n(e) == w]) for w in WS) + f' | {c(L)} | {yy(L)} |')
open('results/rep4d3_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
