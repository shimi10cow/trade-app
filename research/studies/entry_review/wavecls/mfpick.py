# 12/28 (user: 「M15 の形をいくつかチャート候補出して、今回はもう条件じゃなくて M15 の形だけ見る。いいやつも悪いやつも、ずれてるやつも、
#  今までフィードバックした中で M15 ここで入ったらいいのにみたいなやつも。100 件ぐらい、いろんなバリエーションで」):
#  groups on the standard (results/wide_std, 1497) from the M15 swings the trigger saw (results/wide_std/mf.json, mffeat.py). Hold-out years left out,
#  entries already shown in the CK set left out, spread evenly over time. Last group: your M15 ▲ marks (areas db, pb/ps on M15) with the nearest
#  system entry of the same side within 2 days. → results/mf_pick.json (read by mkmf.py)
import json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..')
yr = lambda t: pd.Timestamp(int(t) * 60, unit='s').year
HO = (2008, 2015, 2020)
F = json.load(open(f'{ER}/results/wide_std/mf.json'))
LB = {(x['te'], x['v']): x for x in json.load(open(f'{ER}/results/wide_std/labels.json'))}
E = sorted([e for e in json.load(open(f'{ER}/results/wide_std/wide.json')) if yr(e['te']) not in HO and f"{e['te']},{e['v']}" in F], key=lambda e: e['te'])
CK = {(x['te'], x['v']) for x in json.load(open(f'{ER}/results/ck_pick.json'))}
f = lambda e: F[f"{e['te']},{e['v']}"]
G = [('M15 ネックがただの高値更新（前の高値がネックより下）', lambda e: f(e)['dA'] is not None and f(e)['dA'] < -0.1, 20),
     ('M15 前の高値とネックが同じくらい（±0.1 ATR4）', lambda e: f(e)['dA'] is not None and -0.1 <= f(e)['dA'] <= 0.1, 10),
     ('M15 きれいなダウ転換（前の高値がネックより上）', lambda e: f(e)['dA'] is not None and f(e)['dA'] > 0.1 and not f(e)['dbl'] and f(e)['far'] < 2 and f(e)['impx'] < 3, 12),
     ('M15 きれいなダブルボトム・トップ（前の高値がネックより上）', lambda e: f(e)['dA'] is not None and f(e)['dA'] > 0.1 and f(e)['dbl'] and f(e)['far'] < 2 and f(e)['impx'] < 3, 12),
     ('M15 ネックの前に高値がない（24 時間の中で）', lambda e: f(e)['dA'] is None, 8),
     ('M15 押しの底から遠い所で入った（2 ATR4 以上）', lambda e: f(e)['far'] >= 2, 10),
     ('M15 強い動きで来た後（12 時間で 3 ATR4 以上）', lambda e: f(e)['impx'] >= 3, 10)]
out = []; seen = set(CK)
def waves(te, v):
    now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = {}
    for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
        M[wtf] = []
        for vv in (v, -v):
            mv = [m for m in S[wtf] if m['vw'] == vv]
            k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
            M[wtf] += mv[k0:]
    return M
for g, c, n in G:
    a = [e for e in E if c(e) and (e['te'], e['v']) not in seen]
    P = a if len(a) <= n else [a[round(i * (len(a) - 1) / (n - 1))] for i in range(n)]
    print(g, len(a), '→', len(P), '2R', round(100 * sum(e['mfe'] >= 2 for e in P) / len(P)), '% (all', round(100 * sum(e['mfe'] >= 2 for e in a) / len(a)), '%)')
    for e in P:
        seen.add((e['te'], e['v'])); out.append(dict(g=g, te=e['te'], v=e['v'], lab=LB.get((e['te'], e['v']), {}).get('lab'), mf=f(e), M=waves(e['te'], e['v'])))
R = [json.loads(l[l.index('{'):]) for l in open(f'{ER}/db/areas_20261227s.jsonl') if '{' in l]
U = []
for y in R:
    for o in y['data'].get('objs', []):
        if o.get('type') in ('pb', 'ps') and o.get('tf') == 'M15': U.append(dict(v=1 if o['type'] == 'pb' else -1, t=int(o['t1']), p=float(o['p1'])))
U = sorted(U, key=lambda u: u['t']); g = 'あなたが M15 で ▲ を付けた所（近くのシステムの入りと）'; k = 0
for u in U:
    if yr(u['t']) in HO or k >= 20: continue
    c = [e for e in E if e['v'] == u['v'] and abs(e['te'] - u['t']) <= 2 * 1440 and (e['te'], e['v']) not in seen]
    if not c: continue
    e = min(c, key=lambda e: abs(e['te'] - u['t'])); seen.add((e['te'], e['v'])); k += 1
    out.append(dict(g=g, te=e['te'], v=e['v'], lab=LB.get((e['te'], e['v']), {}).get('lab'), mf=f(e), M=waves(e['te'], e['v']), you=u))
print(g, k)
json.dump(out, open(f'{ER}/results/mf_pick.json', 'w'), ensure_ascii=False); print('出す', len(out))
