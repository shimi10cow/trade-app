# 12/26: the wide population (place + M15 trigger only, results/wide/wide.json) with the as-of wave counts (v4) per TF, and for every
# standard filter whether adding that filter alone drops it (drop = [...]) and whether the full standard keeps it (std).
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves'))
import vnow, pagetime
R = os.path.join(HERE, '..', 'results', os.environ.get('WNAME', 'wide'))
F = ['BR', 'H1S', 'FX3', 'RUNW', 'RUNMAX', 'IMPX', 'CTR', 'OPP', 'LH', 'HZX']
key = lambda e: (e['te'], e['v'])
E = json.load(open(f'{R}/wide.json')); F = [f for f in F if os.path.exists(f'{R}/{f}.json')]   # 12/27: WONLY runs have no filter variants
K = {f: {key(e) for e in json.load(open(f'{R}/{f}.json'))} for f in F}
STD = {key(e) for e in json.load(open(f'{R}/std.json'))} if os.path.exists(f'{R}/std.json') else set()
def state(M, v, te):
    run = [m for m in M if m['vw'] == v and '途中' in m['txt'] and m['t'] <= te]
    pb = [m for m in M if m['vw'] == v and 'なら' in m['txt'] and m['t'] <= te]
    org = [m for m in M if m['vw'] == v and m['txt'] == '起点' and m['t'] <= te]
    if not run: return None
    n = int(''.join(c for c in run[-1]['txt'] if c.isdigit()))
    return dict(ph='押し' if pb and pb[-1]['t'] >= run[-1]['t'] else '推進', n=n + 1 if pb and pb[-1]['t'] >= run[-1]['t'] else n, org=org[-1]['t'] if org else None)
out = []
for k, e in enumerate(E):
    te = e['te']; now = te if pagetime.usdst(te) else te - 60; S = vnow.snapshot(now)
    out.append(dict(te=te, v=e['v'], mfe=e['mfe'], R=e['R'], Ra4=e['Ra4'], line=e['line'], trig=e['trig'],
                    lab={tf: dict(own=state(M, e['v'], te), opp=state(M, -e['v'], te)) for tf, M in S.items()},
                    drop=[f for f in F if key(e) not in K[f]], std=key(e) in STD))
    if k % 300 == 0: print(k, file=sys.stderr)
json.dump(out, open(f'{R}/labels.json', 'w'), ensure_ascii=False); print(len(out), 'std', sum(x['std'] for x in out), 'of', len(STD))
