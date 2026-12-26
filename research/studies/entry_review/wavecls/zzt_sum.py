# 12/26: M15 trigger swing size ZZ (0.3–0.7 ATR4) × M15 correction TL wait (M15TL 1 / 0), 4 sample years, wide population. Stop only.
import json, glob, statistics as st, sys
O = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/784052288241/scratchpad/zzt'
Y = (2006, 2011, 2016, 2019)
r = lambda X, x=2: f"{sum(e['mfe'] >= x for e in X) / len(X):.0%}" if X else '—'
print('| ZZ | TL を待つ | 件数 | 1R | 2R | 3R | 損切り幅（中央、ATR4） | 2R 2006・2016 | 2R 2011・2019 |\n|---|---|---|---|---|---|---|---|---|')
D = {}
for z in ('0.3', '0.4', '0.5', '0.6', '0.7'):
    for t in ('1', '0'):
        E = {y: json.load(open(f'{O}/z{z}_t{t}_{y}.json')) for y in Y}; A = sum(E.values(), []); D[(z, t)] = A
        ev = E[2006] + E[2016]; od = E[2011] + E[2019]
        print(f"| {z} | {'待つ' if t == '1' else '待たない'} | {len(A)} | {r(A,1)} | {r(A)} | {r(A,3)} | {st.median(e['Ra4'] for e in A):.2f} | {r(ev)} | {r(od)} |")
print('\n### TL を待たない時（ZZ 0.5）の入り方の内訳\n| 入り方 | 件数 | 2R |\n|---|---|---|')
A = D[('0.5', '0')]
for k in ('TL抜け→', 'TL未抜け→', ''):
    X = [e for e in A if (k and e['trig'].startswith('M15 ' + k)) or (not k and not ('TL抜け' in e['trig'] or 'TL未抜け' in e['trig']))]
    print(f"| {k or 'TL なし'} | {len(X)} | {r(X)} |")
B = {(e['t0'], e['v']): e for e in D[('0.5', '1')]}; C = {(e['t0'], e['v']): e for e in D[('0.5', '0')]}
both = [k for k in B if k in C and B[k]['te'] != C[k]['te']]
if both:
    print(f"\n同じ触れで入りが変わった {len(both)} 件（待つ→待たない）：早くなった {sum(C[k]['te'] < B[k]['te'] for k in both)}・時間差の中央 {st.median(abs(B[k]['te'] - C[k]['te']) / 60 for k in both):.1f} 時間・"
          f"2R 待つ {r([B[k] for k in both])} → 待たない {r([C[k] for k in both])}・損切り幅 {st.median(B[k]['Ra4'] for k in both):.2f} → {st.median(C[k]['Ra4'] for k in both):.2f}")
