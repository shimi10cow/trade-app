import os, sys, json, pandas as pd
SYM = sys.argv[1]; os.environ.update(SYM=SYM, NESTP='H1', MB4='7', NBR='H1', KDN='H4,H1')
sys.path.insert(0, '../waves'); import vnow, pagetime
D = {'EURUSD': 'eu21c', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'CADJPY': 'cj21', 'EURJPY': 'ej21', 'USDCHF': 'uf21'}[SYM]
K = list(json.load(open(f'../results/{D}/h1mb7.json')))
out = {}
for k in K:
    te, v = map(int, k.split(',')); now = te if pagetime.usdst(te) else te - 60
    r = {}
    for nm, env in (('off', {}), ('v1', {'WK': '2'}), ('v2', {'WK': '2', 'WKV': '2'})):
        for x in ('WK', 'WKV'): os.environ.pop(x, None)
        os.environ.update(env); M = vnow.snapshot(now)['H1']
        r[nm] = [(m['t'], m['txt']) for m in M if m.get('vw') == v and m['t'] >= te - 14 * 1440]   # the last 2 weeks
    if r['off'] != r['v1'] or r['v1'] != r['v2']: out[k] = r
json.dump(out, open(f'../results/{D}/wkcmp.json', 'w')); print(SYM, len(K), 'ヒゲで変わる', sum(r['off'] != r['v1'] for r in out.values()), '直し後で変わる', sum(r['off'] != r['v2'] for r in out.values()), '前と直し後で違う', sum(r['v1'] != r['v2'] for r in out.values()))
