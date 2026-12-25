exec(open('stg9.py').read().split("N=json.load")[0])
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
K=json.load(open('p4g_VIEW_any_PTF.json'))+json.load(open('hx_HZX=10.json'))
rows=[]
for x in L:
    if x['label'] is None: continue
    e=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240]
    if not e: continue
    e=e[0]; v=e['v']; t0=e['t0']; i0=MJ.searchsorted(t0,'right')-1; k1=MJ.searchsorted(t0-12*60)
    a=A4[HJ.searchsorted(t0,'right')-1]; x0=(Ml if v>0 else Mh)[i0-3:i0+1]; b=x0.min() if v>0 else x0.max()
    s2=(Mh if v>0 else Ml)[k1:i0+1]; push=v*((s2.max() if v>0 else s2.min())-b)/a
    rows.append((x['label'],round(push,2),f(x['te']),e.get('trig')))
for r in sorted(rows,key=lambda r:r[1]): print(r)
