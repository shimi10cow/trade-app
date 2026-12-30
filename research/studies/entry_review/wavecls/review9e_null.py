# 12/30 review9e の「たまたま」確かめ：通貨ごとに結果（mfe）をばらばらに入れ替えて、同じ探し方で「断然悪い」が何個出るかを 30 回数える → review9e.md の最後に足す
import random, collections, itertools
ER = '/home/user/trade-app/research/studies/entry_review'
_s = open(f'{ER}/wavecls/review9e.py').read().split("res = []")[0]; exec(_s)
ok = lambda s: s['p'] <= 0.20 and s['pa'] is not None and s['pb_'] is not None and s['pa'] <= 0.25 and s['pb_'] <= 0.25 and s['ns'] >= 3
def scan():
    n = 0; nb = 0
    for k in keys:
        for v in {e['_f'][k] for e in AM}:
            s = grade([e for e in AM if e['_f'][k] == v]); n += bool(s and ok(s))
    for k1, k2 in itertools.combinations(keys, 2):
        vs = collections.defaultdict(list)
        for e in AM: vs[(e['_f'][k1], e['_f'][k2])].append(e)
        for g in vs.values():
            s = grade(g)
            if s and ok(s): n += 1; nb += -tr(g) >= 25
    return n
keys = list(FEAT); real = scan(); rng = random.Random(1); orig = [e['mfe'] for e in AM]; cnt = []
by = collections.defaultdict(list)
for i, e in enumerate(AM): by[e['_sym']].append(i)
for _ in range(30):
    for idx in by.values():
        m = [orig[i] for i in idx]; rng.shuffle(m)
        for i, x in zip(idx, m): AM[i]['mfe'] = x
    cnt.append(scan())
for e, x in zip(AM, orig): e['mfe'] = x
cnt.sort()
txt = ['', '## たまたまでどれくらい出るか', '', f'通貨ごとに結果をばらばらに入れ替えて（条件と結果の結びつきを消して）、同じ探し方を 30 回した。「断然悪い」が出た数：中央 {cnt[15]} 個（少ない方 {cnt[0]}・多い方 {cnt[-1]}）。実際は {real} 個。', f'→ 実際の {real} 個のうち、{cnt[15]} 個くらいはたまたまで出る数。', '']
open(f'{ER}/results/gj21/review9e.md', 'a').write('\n'.join(txt) + '\n'); print('\n'.join(txt))
