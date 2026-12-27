"""Your lines with no similar auto line: what are they like?"""
f=lambda t:__import__('datetime').datetime.fromtimestamp(t*60,__import__('datetime').UTC).strftime('%y-%m-%d %H:%M')
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tldiag3.py').read().split("for k in sorted(C)")[0].replace("C['3 片方の点だけ同じ線はある' if pts else '4 似た線がまったくない']+=1","C['3 片方の点だけ同じ線はある' if pts else '4 似た線がまったくない']+=1\n    if not pts: NO.append(o)").replace("C=collections.Counter(); late=[]","C=collections.Counter(); late=[]; NO=[]"))
FR={}
for tf,rule in (('M15','15min'),('H1','1h'),('H4','4h'),('D1','1D')):
    Y=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': Y=Y[Y.index.dayofweek<5]
    JJ=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc=Y.c.shift(); AA=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
    FR[tf]=(JJ,Y.o.values,Y.h.values,Y.l.values,Y.c.values,AA)
def feat(o,tf):
    JJ,Op,H,L,Cl,AA=FR[tf]; a=JJ.searchsorted(min(o['t1'],o['t2']),'right')-1; b=JJ.searchsorted(max(o['t1'],o['t2']),'right')-1
    if b<=a: return None
    v=lambda i:o['p1']+(o['p2']-o['p1'])*(i-a)/(b-a) if o['t1']<o['t2'] else o['p2']+(o['p1']-o['p2'])*(i-a)/(b-a)
    sup=np.median([L[i]-v(i) for i in range(a,b+1)])>np.median([v(i)-H[i] for i in range(a,b+1)])
    E=L if sup else H; s=1 if sup else -1
    d=np.array([s*(E[i]-v(i))/AA[i] for i in range(a,b+1)]); bo=np.array([s*((min(Op[i],Cl[i]) if sup else max(Op[i],Cl[i]))-v(i))/AA[i] for i in range(a,b+1)])
    return dict(sup=sup,n=b-a,touch=int((np.abs(d)<=0.15).sum()),poke=int((d<-0.15).sum()),maxpoke=round(float(-d.min()),2),bodyx=int((bo<-0.05).sum()),end1=round(float(d[0]),2),end2=round(float(d[-1]),2))
for o in NO[:14]:
    print(o['tf'],f"{f(o['t1'])}→{f(o['t2'])} rt {f(o['rt'])}",'自TF',feat(o,o['tf']))
print('----')
OV=[o for o in O]
cnt=collections.Counter()
for o in OV:
    tf=o['tf']; JJ,Op,H,L,Cl,AA=FR[tf]; a=JJ.searchsorted(min(o['t1'],o['t2']),'right')-1; b=JJ.searchsorted(max(o['t1'],o['t2']),'right')-1
    if b<=a: cnt['点が同じ足']+=1; continue
    T=max(o['rt'],max(o['t1'],o['t2'])+60); iT=JJ.searchsorted(T,'right')-1
    lo,hi=(o['p1'],o['p2']) if o['t1']<o['t2'] else (o['p2'],o['p1'])
    v=lambda i:lo+(hi-lo)*(i-a)/(b-a)
    sup=np.median([L[i]-v(i) for i in range(a,b+1)])>np.median([v(i)-H[i] for i in range(a,b+1)]); s=1 if sup else -1
    bx=[i for i in range(b+1,iT+1) if s*((min(Op[i],Cl[i]) if sup else max(Op[i],Cl[i]))-v(i))<-0.05*AA[i]]
    cnt['引いた時にもう実体で抜けていた' if bx else 'まだ抜けていない']+=1
    cnt['2点目から引くまで '+('1日以内' if (T-max(o['t1'],o['t2']))<=1440 else '1日より後')]+=1
print(dict(cnt))
