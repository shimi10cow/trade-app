# 12/26: summary of vstudy (as-known-then vs final count, at each 4H close) and the long disagreements to show as review items.
import os, sys, json, collections, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import paths
R = json.load(open(f'{paths.OUT}/vstudy.json'))
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%Y-%m-%d %H:%M')
def cat(r):
    t, tf, v, a, ao, h, ho = r
    if h == 0: return 'ended'
    if ao != ho: return 'org'
    if a == h: return 'agree'
    if h == a + 1: return 'lag'      # the next phase is not known yet (a pullback is over only once the next record comes; a high is done only once its Dow point confirms)
    return 'extra' if a > h else 'behind'   # extra: a provisional wave the final count merged; behind: the final count has waves the as-of count did not see
by = collections.defaultdict(list)
for r in R: by[(r[1], r[2])].append(r)
print('時間足  一致  遅れ（次が未確定）  仮の波が消えた  波が足りない  起点違い  （終わった目線）')
for tf in ('W1', 'D1', 'H4', 'H1'):
    c = collections.Counter(cat(r) for v in (1, -1) for r in by[(tf, v)]); n = sum(c.values())
    print(tf, *(f"{c[k] / n:.0%}" for k in ('agree', 'lag', 'extra', 'behind', 'org', 'ended')))
    pr = collections.Counter((r[3], r[5]) for v in (1, -1) for r in by[(tf, v)] if cat(r) in ('extra', 'behind'))
    print('   番号違い（その時点→あと）の多い順', pr.most_common(8))
runs = []
for (tf, v), rs in by.items():
    cur = None
    for r in rs:
        c = cat(r)
        if c in ('extra', 'behind', 'org'):
            if cur and cur['c'] == c and r[0] - cur['t1'] <= 3 * 1440 and (c == 'org' or (r[3], r[5]) == cur['pair']): cur['t1'] = r[0]; cur['n'] += 1
            else:
                if cur: runs.append(cur)
                cur = dict(tf=tf, v=v, c=c, t0=r[0], t1=r[0], n=1, pair=(r[3], r[5]), ao=r[4], ho=r[6])
        else:
            if cur: runs.append(cur); cur = None
    if cur: runs.append(cur)
json.dump(runs, open(f'{paths.OUT}/vruns.json', 'w'))
for tf in ('W1', 'D1', 'H4', 'H1'):
    rr = sorted([x for x in runs if x['tf'] == tf], key=lambda x: -x['n'])
    print(tf, '長く続いた違い', len(rr))
    for x in rr[:12]: print('  ', '買' if x['v'] > 0 else '売', x['c'], x['pair'], d(x['t0']), '〜', d(x['t1']), x['n'], '起点', d(x['ao']) if x['ao'] else '-', d(x['ho']) if x['ho'] else '-')
