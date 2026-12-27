# 12/27 (user: 「レンジは幅で決めず波ベースで。カウントがすぐ途切れる所がレンジ。3 波まで続いたら抜け」): range labels per entry, 4H and 日足.
#  attempt = one count of one view, from its 起点 to its next 起点 (or still running); its max wave n.
#  レンジ中: the latest 2 attempts (both views, by start) both stopped at n <= 2, and no running attempt has reached 3.
#  抜け: the running attempt of view w has reached n >= 3 and the 2 attempts that started before it both stopped at n <= 2 (w = 抜けた向き).
#  箱: the highest / lowest wave point from the start of the first of those failed attempts. Counts as known at the entry (waves/vnow.py).
import json, os, sys, re
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
W = os.environ.get('WNAME', 'wide_std'); D = os.path.join(HERE, '..', 'results', W)
def attempts(M):
    A = []; cur = {}
    for m in sorted(M, key=lambda m: m['t']):
        v = m['vw']
        if m['txt'] == '起点':
            if v in cur: A.append(cur[v])
            cur[v] = dict(v=v, t=m['t'], n=0, run=False, pts=[m['p']])
        elif v in cur:
            d = re.match(r'\d+', m['txt'])
            if d: cur[v]['n'] = max(cur[v]['n'], int(d.group())); cur[v]['pts'].append(m['p'])
    for v in cur: cur[v]['run'] = True; A.append(cur[v])
    return sorted(A, key=lambda a: a['t'])
def lab(M):
    A = attempts(M)
    if len(A) < 3: return dict(st='不明')
    run = [a for a in A if a['run']]
    br = [a for a in run if a['n'] >= 3]
    if br:
        a = max(br, key=lambda a: a['t']); prev = [b for b in A if b['t'] < a['t']][-2:]
        if len(prev) == 2 and all(b['n'] <= 2 for b in prev):
            pts = sum((b['pts'] for b in prev), []); return dict(st='抜け', w=a['v'], n=a['n'], hi=max(pts), lo=min(pts), t0=prev[0]['t'], tb=a['t'])
        return dict(st='トレンド', w=a['v'], n=a['n'])
    last = A[-2:]
    if all(b['n'] <= 2 for b in last):
        pts = sum((b['pts'] for b in last), []); return dict(st='レンジ中', hi=max(pts), lo=min(pts), t0=last[0]['t'])
    return dict(st='トレンド中の押し')
def one(x):
    import vnow, pagetime
    te = x['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now, upto='H4')
    return dict(te=te, v=x['v'], mfe=x['mfe'], rg={tf: lab(S[tf]) for tf in ('H4', 'D1')})
if __name__ == '__main__':
    L = json.load(open(f'{D}/labels.json'))
    with Pool(4) as p: R = p.map(one, L, chunksize=20)
    json.dump(R, open(f'{D}/range.json', 'w'), ensure_ascii=False); print('range', len(R))
