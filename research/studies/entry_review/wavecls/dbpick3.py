# 12/27 (user: 「今候補に上がってるやつで弾くもんがないかチェックする。また上げていい」): double bottoms passing the candidate shape rules
#  (results/wide_dbr/db_shape_all.json ok), not shown before, one per double bottom, spread over time; wave points as in w3pick.py. → results/db_pick3.json
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..')
seen = {x['ta'] for f in ('db_pick', 'db_pick50') for x in json.load(open(f'{ER}/results/{f}.json'))} | {19029780, 21769560}
X = sorted([x for x in json.load(open(f'{ER}/results/wide_dbr/db_shape_all.json')) if x['ok'] and x['ta'] not in seen], key=lambda x: x['te'])
u = set(); X = [x for x in X if not ((x['ta'], x['tb']) in u or u.add((x['ta'], x['tb'])))]
K = int(os.environ.get('K', '40')); P = X[::max(1, len(X) // K)][:K]
print('該当', len(X), '出す', len(P))
out = []
for x in P:
    te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = {}
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        M[wtf] = []
        for vv in (x['v'], -x['v']):
            mv = [m for m in S[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            M[wtf] += mv[k0:]
    g = f"候補の形（間 {x['w']} 本・ネックの頂 {x['bn']} 本）"
    out.append(dict(x, g=g, M=M))
json.dump(out, open(f'{ER}/results/db_pick3.json', 'w'), ensure_ascii=False)
