"""12/27: compare two wide populations (2R rate, A/B years, per 推進TL timeframe, dropped / added). argv: before after (results/ folder names)"""
import json, sys, pandas as pd
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
def r(X):
    if not X: return '0'
    E = [e for e in X if yr(e['te']) % 2 == 0]; O = [e for e in X if yr(e['te']) % 2 == 1]; f = lambda Y: f"{sum(e['mfe'] >= 2 for e in Y) / len(Y):.0%}" if Y else '-'
    return f"{len(X)} 件 2R {f(X)}（偶 {f(E)}・奇 {f(O)}）"
A = json.load(open(f'results/{sys.argv[1]}/wide.json')); B = json.load(open(f'results/{sys.argv[2]}/wide.json'))
KA = {(e['te'], e['v']) for e in A}; KB = {(e['te'], e['v']) for e in B}
tl = lambda X: [e for e in X if '推進TL' in e['line']]
print('前', r(A), '| 推進TL', r(tl(A))); print('後', r(B), '| 推進TL', r(tl(B)))
print('落ちた', r([e for e in A if (e['te'], e['v']) not in KB]), '| 増えた', r([e for e in B if (e['te'], e['v']) not in KA]), '| 同じ', len(KA & KB))
tfs = lambda e: {k.split()[-1] for k in e['line'].split('・') if k.startswith('推進TL')}
for tf in ('D1', 'H4', 'H1'): print(tf, '前', r([e for e in A if tf in tfs(e)]), '→ 後', r([e for e in B if tf in tfs(e)]))
