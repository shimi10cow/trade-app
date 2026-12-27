# 12/27 (user: 「チャートで見る」): picks among the entries PHTR=1 removed where the H4 Dow had not turned yet (results/ph_door.jsonl),
#  10 spread over the years (half reached 2R), with the wave points of 日足・4H・1時間 as in w3pick.py. → results/ph_pick.json (read by mkph.py).
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..')
X = {(x['te'], x['v']) for x in map(json.loads, open(f'{ER}/results/ph_door.jsonl')) if not x['now_v']}
L = sorted([x for x in json.load(open(f'{ER}/results/wide_tlc/labels.json')) if (x['te'], x['v']) in X], key=lambda x: x['te'])
ok = [x for x in L if x['mfe'] >= 2]; ng = [x for x in L if x['mfe'] < 2]
P = ok[::max(1, len(ok) // 5)][:5] + ng[::max(1, len(ng) // 5)][:5]
out = []
for x in sorted(P, key=lambda x: x['te']):
    te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = {}
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        M[wtf] = []
        for vv in (x['v'], -x['v']):
            mv = [m for m in S[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            M[wtf] += mv[k0:]
    out.append(dict(g='4H 転換前の前の高値', te=te, v=x['v'], lab=x['lab'], M=M))
json.dump(out, open(f'{ER}/results/ph_pick.json', 'w'), ensure_ascii=False); print(len(L), '出す', len(out), sum(x['mfe'] >= 2 for x in P))
