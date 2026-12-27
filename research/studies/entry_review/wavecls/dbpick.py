# 12/27 (user: 「該当するやつピックアップしてチャート見せて。怪しいのもこの際チェックする」): picks of the relaxed W (DBN=3, results/wide_dbr/db.json)
#  outside the W decided on 11/15, per bin of the move before (r) and 2nd low - 1st (d), with the wave points as in w3pick.py. → results/db_pick.json
import json, os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
ER = os.path.join(HERE, '..')
D = sorted(json.load(open(f'{ER}/results/wide_dbr/db.json')), key=lambda x: x['te'])
seen = set(); D = [x for x in D if not ((x['ta'], x['tb']) in seen or seen.add((x['ta'], x['tb'])))]   # one entry per double bottom
d06 = {19029780, 21769560}
N50 = int(os.environ.get('N50', '0'))   # 12/27 (user: 「もっといっぱいあげていい。50 件でも」): 7 bins x 7, the 17 already shown left out
if N50:
    done = {x['ta'] for x in json.load(open(f'{ER}/results/db_pick.json'))} | d06
    D = [x for x in D if x['ta'] not in done]
G0 = [('前の動き 8〜12 ATR', lambda x: 8 <= x['r'] < 12 and 0 <= x['d'] <= 0.5, 3), ('前の動き 12 ATR 以上', lambda x: x['r'] >= 12, 3),
     ('2 つ目がヒゲで下・深い（0.3 ATR 超）', lambda x: x['d'] < -0.3, 3), ('2 つ目がヒゲで下・浅い（0.3 ATR まで）', lambda x: -0.3 <= x['d'] < 0, 2),
     ('2 つ目が 0.5〜1.0 ATR 上', lambda x: 0.5 < x['d'] < 1.0, 3), ('2 つ目が 1.0〜1.5 ATR 上', lambda x: x['d'] >= 1.0, 3)]
G = [(n, f, 7) for n, f, _ in G0] + [('前に決めた W（4〜8・0〜0.5）', lambda x: 4 <= x['r'] < 8 and 0 <= x['d'] <= 0.5, 8)] if N50 else G0
out = []; used = set()
for name, f, k in G:
    s = [x for x in D if f(x) and x['ta'] not in d06 and x['ta'] not in used]
    if N50: s = [x for x in s if not (4 <= x['r'] < 8 and 0 <= x['d'] <= 0.5)] if not name.startswith('前に決めた') else s
    ok = [x for x in s if x['mfe'] >= 2]; ng = [x for x in s if x['mfe'] < 2]; a = min(len(ok), (k + 1) // 2); b = min(len(ng), k - a); a = min(len(ok), k - b)
    P = ok[::max(1, len(ok) // max(1, a))][:a] + ng[::max(1, len(ng) // max(1, b))][:b]
    if name.startswith('2 つ目がヒゲで下・深い') and s:   # the deepest wick too (怪しいもの)
        z = min(s, key=lambda x: x['d']); P = [z] + [x for x in P if x is not z][:k - 1]
    if name.startswith('前の動き 12') and s:
        z = max(s, key=lambda x: x['r']); P = [z] + [x for x in P if x is not z][:k - 1]
    print(name, '該当', len(s), '出す', len(P))
    for x in P:
        used.add(x['ta']); te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now); M = {}
        for wtf, days in (('D1', 400), ('H4', 60), ('H1', 10)):
            M[wtf] = []
            for vv in (x['v'], -x['v']):
                mv = [m for m in S[wtf] if m['vw'] == vv]
                k0 = max([j for j, m in enumerate(mv) if m['txt'] == '起点' and m['t'] >= te - days * 1440] or [max([j for j, m in enumerate(mv) if m['txt'] == '起点'] or [0])])
                M[wtf] += mv[k0:]
        out.append(dict(x, g=name, M=M))
json.dump(out, open(f'{ER}/results/db_pick' + ('50' if N50 else '') + '.json', 'w'), ensure_ascii=False); print('計', len(out))
