import json,sys,datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
K=json.load(open(sys.argv[1]))
for x in L:
    if x['label']!=1: continue
    if any(e['v']==x['v'] and abs(e['te']-x['te'])<=120 for e in K): continue
    nb=sorted([e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=24*60],key=lambda e:abs(e['te']-x['te']))
    print(f(x['te']),'→ 一番近い',[(f(e['t0']),f(e['te']),round((e['te']-x['te'])/60,1),e['line']) for e in nb[:2]])
