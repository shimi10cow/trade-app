exec(open('nk.py').read().split("rows=[]")[0])
K=json.load(open('h_e4f266.json')); lab={(x['v'],x['te']):x['label'] for x in L}
R=[]
for e in K:
    v,t0,te=e['v'],e['t0'],e['te']
    if 'ダウ転換' not in e['trig'] or 'TL抜け' in e['trig']: continue
    a4=A4[HJ.searchsorted(t0,'right')-1]; ie=MJ.searchsorted(te,'right')-1
    P=zigzag(MJ.searchsorted(t0-24*60),ie,0.5*a4); Q=[p for p in P if p[0]==v]; lw=[p for p in P if p[0]==-v]
    if not Q: continue
    n=1
    for k in range(len(Q)-1,0,-1):
        if v*(Q[k][2]-Q[k-1][2])>0: n+=1
        else: break
    q=Q[-1]; bot=(Ml if v>0 else Mh)[q[1]+1:ie]; b=float(bot.min() if v>0 else bot.max()); before=[p for p in lw if p[1]<q[1]]
    hl=round(v*(b-before[-1][2])/a4,2) if before else None
    lb=[l for (vv,tt),l in lab.items() if vv==v and abs(tt-te)<=240]
    R.append((f(te),'買' if v>0 else '売',n,hl,lb[0] if lb else '-',round(_run4(v,t0),1)))
for r in sorted(R): print(r)
print(len(R))
