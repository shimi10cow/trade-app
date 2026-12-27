exec(open('runf.py').read().split("rows=[]")[0])
K=json.load(open('w_any_noimp.json'))+json.load(open('w_u_noimp.json'))
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
rows=[]
for x in L:
    if x['label'] is None: continue
    e=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240]
    if not e: continue
    e=min(e,key=lambda e:abs(e['te']-x['te'])); v,t0=e['v'],e['t0']
    k=T4.searchsorted(t0,'right')-1; same=S4[k][1]==v
    typ='DB/DT' if ('ダブル' in e['trig']) else 'ダウ転換'
    rows.append((typ,x['label'],round(run(v,t0),1),npull(v,t0),'H4同' if same else 'H4逆',f(x['te']),e['trig']))
for t in ('DB/DT','ダウ転換'):
    print('==',t)
    for r in sorted([r for r in rows if r[0]==t],key=lambda r:r[2]): print('  ','良' if r[1] else '悪',r[2],'押し',r[3],r[4],r[5],r[6])
