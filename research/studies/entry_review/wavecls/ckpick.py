# 12/27 (user: 「チャートで見たい、全体的に。一個一個チャートで見て、これでいいよってなったら消す。気になるやつは全部チャートに起こして」):
#  H1 cells to check on the standard (results/wide_std, 1644), hold-out years left out. Per group, entries spread evenly over time (all if few).
#  Wave points as in w3pick.py. → results/ck_pick.json (read by mkck.py)
import json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..')
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year
L = sorted([x for x in json.load(open(f'{ER}/results/wide_std/labels.json')) if yr(x['te']) not in (2008, 2015, 2020)], key=lambda x: x['te'])
own = lambda x: x['lab']['H1']['own']['n'] if x['lab']['H1']['own'] else None
opp = lambda x: x['lab']['H1']['opp']['n'] if x['lab']['H1']['opp'] else None
tg = lambda x: None if own(x) is None else (own(x) if own(x) % 2 else own(x) + 1)
G = [('1時間 3×なし', lambda x: tg(x) == 3 and opp(x) is None, 40),
     ('1時間 5×1', lambda x: tg(x) == 5 and opp(x) == 1, 25),
     ('1時間 3×2', lambda x: tg(x) == 3 and opp(x) == 2, 25),
     ('1時間 5×2', lambda x: tg(x) == 5 and opp(x) == 2, 25),
     ('推進TL H1・1時間 狙う波 5（他のマス）', lambda x: tg(x) == 5 and opp(x) not in (1, 2) and '推進TL H1' in x['line'], 25)]
out = []; seen = set()
for g, c, n in G:
    a = [x for x in L if c(x) and (x['te'], x['v']) not in seen]
    P = a if len(a) <= n else [a[round(i * (len(a) - 1) / (n - 1))] for i in range(n)]
    print(g, len(a), '→', len(P), '2R', round(100 * sum(x['mfe'] >= 2 for x in P) / len(P)), '% (cell', round(100 * sum(x['mfe'] >= 2 for x in a) / len(a)), '%)')
    for x in P:
        seen.add((x['te'], x['v'])); te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = {}
        for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
            M[wtf] = []
            for vv in (x['v'], -x['v']):
                mv = [m for m in S[wtf] if m['vw'] == vv]
                k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
                M[wtf] += mv[k0:]
        out.append(dict(g=g, te=te, v=x['v'], lab=x['lab'], M=M))
json.dump(out, open(f'{ER}/results/ck_pick.json', 'w'), ensure_ascii=False); print('出す', len(out))
