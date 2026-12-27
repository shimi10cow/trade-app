import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('sm.py').read())
for t0 in(15,16,17):
  for t1 in(22,23):
    for th in(.89,.9,.91,.92):
        F={}
        for (d,p),(m,at,v,c) in M.items():
            k=[h for h,x in zip(range(15,24),m) if t0<=h<=t1 and abs(x)>=th]
            if k: F[d,p,'buy' if m[k[0]-15]>0 else 'sell']=k[0]
        e=[]
        for k in set(F)&set(ac):
            if ac[k]!=ac[k]: continue
            m,at,v,c=M[k[:2]]; h=F[k]; e.append(abs((1 if k[2]=='buy' else -1)*(v[min(c,h*60+360)//60+8]-v[h+8])-2.3-ac[k]))
        e=np.array(e); print(t0,t1,th,'発火',len(F),'的中',len(set(F)&set(ac)),'/',len(ac),'値幅±3pips',(e<3).sum(),'±5',(e<5).sum(),'/',len(e),'空振り',[(str(d),p) for d,p,s in sorted(set(F)-set(ac))] if th==.91 and t1==23 else '')
