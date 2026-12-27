# 12/27 (user: 「このあたり全部確認します。チャートで見せて」): picks for the 3 波の中 checks, in a clean env (as labelwide.py), with the wave
#  points of 日足・4H・1時間 (both views) as known at the entry. → results/w3_pick.json (read by mkw3.py).
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..'); yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year; HO = (2008, 2015, 2020)
L = [x for x in json.load(open(f'{ER}/results/wide_std/labels.json')) if yr(x['te']) not in HO]
own = lambda x, tf: x['lab'][tf]['own']['n'] if x['lab'][tf]['own'] else None
opp = lambda x, tf: x['lab'][tf]['opp']['n'] if x['lab'][tf]['opp'] else None
tg = lambda x, tf: None if own(x, tf) is None else (own(x, tf) if own(x, tf) % 2 else own(x, tf) + 1)
G = [('1時間 3×なし・4H 1 波狙い', lambda x: own(x, 'H1') == 3 and opp(x, 'H1') is None and tg(x, 'H4') == 1, 5),
     ('4H 3×なし・日足 1 波狙い', lambda x: own(x, 'H4') == 3 and opp(x, 'H4') is None and tg(x, 'D1') == 1, 5)]
for tf, nm in (('H1', '1時間'), ('H4', '4H')):
    for o in (2, 4, 6): G.append((f'{nm} 3×{o}', (lambda tf, o: lambda x: own(x, tf) == 3 and opp(x, tf) == o)(tf, o), 3 if tf == 'H1' else 2))
out = []; used = set()
for name, f, k in G:
    s = sorted([x for x in L if f(x) and (x['te'], x['v']) not in used], key=lambda x: x['te']); ok = [x for x in s if x['mfe'] >= 2]; ng = [x for x in s if x['mfe'] < 2]
    a = min(len(ok), (k + 1) // 2); b = min(len(ng), k - a); a = min(len(ok), k - b)
    P = ok[::max(1, len(ok) // max(1, a))][:a] + ng[::max(1, len(ng) // max(1, b))][:b]
    print(name, '該当', len(s), '出す', len(P))
    for x in P:
        used.add((x['te'], x['v'])); te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now)
        M = {}
        for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
            M[wtf] = []
            for vv in (x['v'], -x['v']):
                mv = [m for m in S[wtf] if m['vw'] == vv]
                k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
                M[wtf] += mv[k0:]
        out.append(dict(g=name, te=te, v=x['v'], lab=x['lab'], M=M))
json.dump(out, open(f'{ER}/results/w3_pick.json', 'w'), ensure_ascii=False); print('pick', len(out))
