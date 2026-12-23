"""Test the view flow (CHART_READING 12) on the 3 windows: D1 shape -> deciding lines -> wait. Grid over break size and range threshold."""
import sys,itertools
SRC=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep3.py').read().split("U=[(")[0]
exec(SRC.replace("CL=0.6; NB=3","CL=99; NB=4"))
exec("def zz"+open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep3.py').read().split("def zz")[1].split("print('起点")[0])
def origin(t,v,ml=10):
    G=[g for g in segs(ml) if g[0]<=t and g[1]==v]
    if not G: return None
    tf=G[-1][0]; P=[r for r in PD[:PK['D1'].searchsorted(tf,'right')] if r[1]==-v]; return P[-1][2] if P else None
def eff(t,N=30):
    i=DJ.searchsorted(t,'right')-1; return abs(Dc[i]-Dc[i-N])/np.abs(np.diff(Dc[i-N:i+1])).sum()
def d1trend(t):
    k=SK['D1'].searchsorted(t,'right')-1; return S1[k][1]
def rangebreak(v,t,N=30):
    """range low (buy view) clearly broken: NB H4 closes below the lowest D1 low of the previous N days"""
    i=DJ.searchsorted(t,'right')-1; lo=(Dl if v>0 else Dh)[i-N:i]; lv=lo.min() if v>0 else lo.max()
    j=HJ.searchsorted(t,'right')-1; return all(v*(Hc[j-q]-lv)<0 for q in range(NB))
def state(u,t,ER):
    if eff(t)<=ER: return 'レンジ'
    tr=d1trend(t)
    if tr!=u: return '日足逆'
    o=origin(t,u); w=zz(t,u,o,2.0,0.38) if o else 1
    return '伸び切り' if w>=5 else '余地あり'
def fire(u,t,ER):
    st=state(u,t,ER); back=3*1440
    if st=='レンジ': return st, rangebreak(u,t) or d1trend(t)==-u and SK['D1'][SK['D1'].searchsorted(t,'right')-1]>t-back
    a,b,c=e1(u,t,back),e2(u,t,back),e3(u,t,back)
    if st=='余地あり': return st, a and b
    return st, a+b+c>=2
res=[]
for nb,ER in itertools.product((2,4,6),(0.08,0.10,0.15)):
    NB=nb; F=[]; cnt={}
    for name,a,b in WIN:
        last=-1e9
        for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
            t=HJ[i]; u=uview(t)
            if u not in(1,-1) or t-last<3*1440: continue
            st,ok=fire(u,t,ER); cnt[st]=cnt.get(st,0)+1
            if ok: last=t; F.append((t,u,st,any(e[1]!=u for e in EV if t-12*60<=e[0]<=t+2*1440)))
    # switches caught: a fire within 2 days before (or 12h after) the user's change
    sw=[(E[0],E[1]) for k,E in enumerate(EV) if k and EV[k-1][1] in(1,-1) and E[1]!=EV[k-1][1] and any(a<=E[0]<=b for _,a,b in WIN)]
    caught=sum(any(e-2*1440<=t<=e+12*60 for t,_,_,_ in F) for e,_ in sw)
    res.append(dict(本数=nb,レンジ効率=ER,鳴った=len(F),あなたも変えた=sum(x[3] for x in F),変えた所を拾えた=f"{caught}/{len(sw)}"))
    if nb==4 and ER==0.10: FF=F; CC=cnt
print(pd.DataFrame(res).to_string(index=False))
print('\n本数 4・効率 0.10 の時：日足の形ごとの H4 足の数',CC)
print(pd.DataFrame([dict(when=f(t),目線=u,日足の形=s,あなたも変えた=c) for t,u,s,c in FF]).to_string(index=False))
