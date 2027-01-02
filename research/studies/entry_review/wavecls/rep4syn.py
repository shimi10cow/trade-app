"""1/2 あなた「今まで見てきたものを総合して考えて。理にかなっていること。切る時は『何以上は全部』で、間だけ切るのはなし。MA、H1 の 1 波あたりで持っていくしかないかも。効いていない通貨を切る判断も」:
土台（4,981 件）に、一方向の切り（しきい値）だけを重ねる：D＝日足の入りの向きの数えが 1〜2 波（3 波以降・数えなしを切る）、M＝H1 の MA ok（20 が 75 の入りの側・75 が入りの向きに傾く）、
H＝H1 の 1〜3 波（4 波以降を切る）。組み合わせごとに件数・スプ込み 2R・1 回あたり R・前半 / 後半・プラスの年・通貨ごと。読むだけ。"""
import runpy, io, contextlib, collections, itertools
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4score.py')
B, r, yr, n, ev, parts = G['B'], G['r'], G['yr'], G['n'], G['ev'], G['parts']
S = ['EURUSD', 'AUDUSD', 'GBPUSD', 'USDCAD', 'USDJPY', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY', 'GOLD', 'BTCUSD']
dn = lambda e: ((e['lab'].get('D1') or {}).get('own') or {}).get('n')
F = {'D 日足 1〜2 波': lambda e: dn(e) in (1, 2), 'M H1 の MA ok': lambda e: parts(e)[2] == 1, 'H H1 の 1〜3 波': lambda e: n(e) in (1, 2, 3)}
def row(t, L):
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    ps = ' '.join(f"{s[:3]}{s[3:6] or ''}:{round(r(X))}" for s in S for X in [[e for e in L if e['_s'] == s]] if len(X) >= 20)
    bad = sum(1 for s in S for X in [[e for e in L if e['_s'] == s]] if len(X) >= 20 and r(X) < 33.3)
    return f"| {t} | {len(L)} | {r(L):.1f}%・{ev(L):+.2f}R | {r(h):.0f} / {r(k):.0f}% | {sum(1 for y in Y if ev(Y[y]) > 0)} / {len(Y)} | {bad} | {ps} |"
out = ['# 土台に一方向の切りだけを重ねる（11 通貨、1/2）', '', '2R＝スプ込み。1 回あたり＝3p−1（損切り 1R・利確 2R）。「とんとん割れの通貨」＝20 件以上あって 2R が 33.3% 未満の通貨の数。', '',
       '| 組み合わせ | 件数 | 2R・1 回あたり | 前半 / 後半 | プラスの年 | とんとん割れの通貨 | 通貨ごとの 2R（20 件以上） |', '|---|---|---|---|---|---|---|', row('土台', B)]
for k in (1, 2, 3):
    for c in itertools.combinations(F, k):
        out.append(row(' ＋ '.join(c), [e for e in B if all(F[x](e) for x in c)]))
open('results/rep4syn_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
