import os,json,datetime
os.environ.update(VIEW='any',HZX='10',BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3',RUNW='9')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
K=json.load(open('e_6acd84.json'))
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
rows=[]
for x in L:
    if x['label'] is None: continue
    c=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240]
    if not c: continue
    e=min(c,key=lambda e:abs(e['te']-x['te'])); v,t0,te=e['v'],e['t0'],e['te']
    a4=A4[HJ.searchsorted(t0,'right')-1]; ie=MJ.searchsorted(te,'right')-1
    P=zigzag(MJ.searchsorted(t0-24*60),ie,0.5*a4)
    Q=[p for p in P if p[0]==v]; lw=[p for p in P if p[0]==-v]
    if not Q: continue
    q=Q[-1]; n=1
    for k in range(len(Q)-1,0,-1):
        if v*(Q[k][2]-Q[k-1][2])>0: n+=1
        else: break
    after=[p for p in lw if p[1]>q[1]]; bot=(Ml if v>0 else Mh)[q[1]+1:ie]; b=float(bot.min() if v>0 else bot.max()) if len(bot) else None
    before=[p for p in lw if p[1]<q[1]]
    hl = None if (b is None or not before) else round(v*(b-before[-1][2])/a4,2)
    rows.append((x['label'],n,hl,f(x['te']),e['trig']))
for r in sorted(rows,key=lambda r:(r[1],r[2] if r[2] is not None else 9)): print(r)
