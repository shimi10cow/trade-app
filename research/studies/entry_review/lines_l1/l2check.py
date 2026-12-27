"""12/27 L2: for each redraw the user drew (areas DB, lines on the WF1/WT1/WT2 items), is that line in the given line file, and drawn before the entry?
argv: ptl json"""
import json, sys, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'
j = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%y-%m-%d %H:%M')
D = {json.loads(l)['id']: json.loads(l)['data'] for l in open(f'{ER}/db/areas_20261227e.jsonl') if l.strip().startswith('{')}
U = {}
for k in D:
    for x in D[k]['objs']:
        if x.get('type') == 't' and x.get('chk'): U.setdefault(x['chk'], []).append(x)
IT = {}
for f in ('chk_wf1.json', 'chk_wt1.json', 'chk_review_20261227.json'):
    for x in json.load(open(f'{ER}/results/{f}')): IT[x['id']] = x
PT = json.load(open(sys.argv[1]))
CASES = ['WT1-H4-2025-03-11', 'WF1-H4-2017-09-01', 'WT1-H4-2013-10-23', 'WT1-H4-2025-05-21', 'WT2-H1-2024-11-11', 'WT2-H1-2018-06-30', 'WF1-H1-2017-10-19',
         'WT1-H4-2013-08-20', 'WT1-H4-2017-07-12', 'WT1-H4-2018-09-13', 'WT1-H1-2007-12-28', 'WT1-H1-2009-10-14', 'WT1-H1-2026-02-03', 'WT2-H1-2023-07-27']
ok = 0
for c in CASES:
    k = [i for i in IT if c in i][0]; x = IT[k]; ln = x['lns'][0]
    us = [u for u in U.get(k, []) if u['tf'] == ln['tf'] and abs(min(u['t1'], u['t2']) - ln['ta']) <= 60]
    if not us: print(c, 'あなたの線なし'); continue
    u = us[0]; (t1, p1), (t2, p2) = sorted([(u['t1'], u['p1']), (u['t2'], u['p2'])])
    m = [r for r in PT.get(ln['tf'], []) if abs(r[2] - t1) <= 60 and abs(r[4] - t2) <= {'H1': 60, 'H4': 240}[ln['tf']]]   # one bar: the page's feed and the 20-year feed differ by a bar at times
    old = [r for r in PT.get(ln['tf'], []) if r[2] == ln['ta'] and r[4] == ln['tb'] and r[0] <= x['t'] < r[1]]
    good = any(r[0] <= x['t'] + 60 for r in m); ok += good
    print('○' if good else '×', c, '入り', j(x['t']), '| あなたの線', j(t2), '→', [(j(r[4]), '引く', j(r[0])) for r in m] or 'なし', '| 自動の線がまだ生きている' if old else '')
print('意図通り', ok, '/', len(CASES))
