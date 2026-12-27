# 12/27 (user: 「結構いっぱいチェックつけたけど、それが改善してるのか気になる」): your E1 answers as targets, checked in each run.
#  want  = a time you want the entry at (WE2 「きっかけ1 で入りたい」 → that trigger; a 買/売 mark you put on the chart)
#  avoid = an entry you do not want (WE2 「入りたくない」「スルーでいい」)
#  A target is met when the run has an entry on that side within 30 min (want), or none within 2 h (avoid).
# argv: results folders to compare, e.g. wide_cd5r3 wide_t15 wide_t15s
import json, sys, re, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
ts = lambda s: int(pd.Timestamp(s).value // 60_000_000_000)
IT = {x['id']: x for x in json.load(open(f'{ER}/results/chk_e1b_20261227.json'))}
N = {}
for l in open(f'{ER}/db/whynot_20261227g.jsonl'):
    try: y = json.loads(l); N[y['id']] = ((y['data'].get('ans') or '') + ' ' + (y['data'].get('note') or '')).strip()
    except Exception: pass
MK = {}
for l in open(f'{ER}/db/areas_20261227g.jsonl'):
    try: y = json.loads(l)
    except Exception: continue
    for o in (y['data'].get('objs') or []):
        if 'WE2' in str(o.get('chk', '')) and o.get('type') in ('pb', 'ps') and not o.get('del'): MK[o['chk']] = (o['t1'], 1 if o['type'] == 'pb' else -1)
T = []
for k, x in IT.items():
    a = N.get(k, ''); v = x['s']; yr = k[11:15]
    if k in MK: T.append(('want', k, MK[k][0], MK[k][1], 'あなたの印'))
    elif 'きっかけ1 で入りたい' in a or '最初のきっかけ位置で入るのが綺麗' in a:
        c = [r for r in x['pts'] if r['k'] == 'きっかけ1'][0]['c'][0]['t']; m = re.match(r'(\d\d-\d\d \d\d:\d\d)', c)
        T.append(('want', k, ts(f'{yr}-{m.group(1)}'), v, 'きっかけ1'))
    elif '入りたくない' in a or 'スルーで良い' in a or 'スルーでいい' in a:
        T.append(('avoid', k, x['t'] - 3 * 60, v, '今の入り'))
print('目標', len(T), '（入ってほしい', sum(t[0] == 'want' for t in T), '・入ってほしくない', sum(t[0] == 'avoid' for t in T), '）')
for W in sys.argv[1:]:
    E = json.load(open(f'{ER}/results/{W}/wide.json')); ok = []
    for kind, k, t, v, nm in T:
        hit = any(e['v'] == v and abs(e['te'] - t) <= (30 if kind == 'want' else 120) for e in E)
        ok.append(hit if kind == 'want' else not hit)
    print(W, f'{sum(ok)}/{len(T)} 合う', ' '.join(('○' if o else '×') + T[i][1][11:21] for i, o in enumerate(ok)))
