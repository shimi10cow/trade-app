# 12/27 (user: 「1時間 7 波の中から先は全部切る。TL が引ける前の入りも削除。ちゃんと削除できてるか確かめて」):
#  H1CUT: drop entries whose 1時間 own view is n >= 7 (labels.json). Then check every answered WH7 item: still in or gone, and why.
import json, sys, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
yr = lambda t: pd.Timestamp(t * 60, unit='s').year
r2 = lambda a: sum(x['mfe'] >= 2 for x in a) / len(a) if a else 0
pc = lambda a: f"{round(100 * r2(a))}%（{len(a)}）"
ev = lambda a: pc(a) + '  偶 ' + pc([x for x in a if yr(x['te']) % 2 == 0]) + ' / 奇 ' + pc([x for x in a if yr(x['te']) % 2])
cut = lambda x: x['lab']['H1']['own'] and x['lab']['H1']['own']['n'] >= 7
N = {}
for l in open(f'{ER}/db/whynot_20261227i.jsonl'):
    try: y = json.loads(l); N[y['id']] = y['data']
    except: pass
W7 = json.load(open(f'{ER}/results/chk_w7_20261227.json'))
for W in sys.argv[1:]:
    L = json.load(open(f'{ER}/results/{W}/labels.json')); K = [x for x in L if not cut(x)]
    print(f'\n## {W}\n全部 {ev(L)}\n1時間 7 波から先を切った後 {ev(K)}（切った {len(L) - len(K)} 件 {pc([x for x in L if cut(x)])}）')
    for it in W7:
        te = int(pd.Timestamp(it['id'][11:].replace('-', ' ', 3).replace(' ', '-', 2)[:10] + ' ' + it['id'][-4:-2] + ':' + it['id'][-2:]).value // 60_000_000_000)
        m = [x for x in L if abs(x['te'] - te) <= 15]
        d = N.get(it['id'], {}); a = (d.get('ans') or d.get('note') or '')[:18]
        st = '入りがない（線で消えた）' if not m else ('消える（1時間 7 波から先）' if cut(m[0]) else '残る')
        print(f"  {it['id'][11:]}  {st:14}  {m[0]['line'] if m else '':18}  答え: {a}")
