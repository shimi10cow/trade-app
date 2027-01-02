"""1/2 あなた「H4 の波の優位性で EA を 1 つ作りたい。それぞれの波の成績を出して。通貨によって違うから悩むところ」: 11 通貨の H4 の波 × 通貨（スプ込み 2R）、前半・後半。読むだけ。"""
import datetime, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep11.py')
ALL, h4n = G['ALL'], G['h4n']
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
W = [f'押し {n}波' for n in (2, 4, 6)] + ['押し 8波以上'] + [f'推進 {n}波' for n in (1, 3, 5, 7)] + ['推進 8波以上']
S = ['EURUSD', 'AUDUSD', 'GBPUSD', 'USDCAD', 'USDJPY', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY', 'GOLD', 'BTCUSD']
r = lambda L: round(100 * sum(e['okc'] for e in L) / len(L)) if len(L) >= 30 else None
c = lambda L: '—' if r(L) is None else f'{r(L)}'
out = ['# H4 の波 × 通貨（スプ込み 2R の割合 %、11 通貨、1/2）', '', '30 件未満は —。「全体」は 11 通貨まとめ（件数）。', '',
       '| H4 の波 | 全体 | 前半〜2014 | 後半 2015〜 | ' + ' | '.join(S) + ' | 全体より 3 以上良い通貨 | 3 以上悪い通貨 |', '|---' * (len(S) + 6) + '|']
for w in W:
    L = [e for e in ALL if h4n(e) == w]; base = r(L)
    per = {s: [e for e in L if e['_s'] == s] for s in S}
    up = [s for s in S if r(per[s]) is not None and r(per[s]) - base >= 3]; dn = [s for s in S if r(per[s]) is not None and base - r(per[s]) >= 3]
    out.append(f"| {w} | {base}%（{len(L)}） | {c([e for e in L if yr(e['te']) <= 2014])} | {c([e for e in L if yr(e['te']) > 2014])} | " + ' | '.join(c(per[s]) for s in S) + f" | {'・'.join(up)} | {'・'.join(dn)} |")
out.append(f"| 全部 | {r(ALL)}%（{len(ALL)}） | {c([e for e in ALL if yr(e['te']) <= 2014])} | {c([e for e in ALL if yr(e['te']) > 2014])} | " + ' | '.join(c([e for e in ALL if e['_s'] == s]) for s in S) + ' | | |')
open('results/rep11p_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
