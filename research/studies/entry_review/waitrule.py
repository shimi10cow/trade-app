"""Stage A -> wait, per CHART_READING 11: clear breaks (close beyond by >=0.3 ATR4, or 2 closes in a row) of
 E1 the H4 propulsion line (2nd point only after a clear new high), E2 a CLEAN H4 fort (pullback >=1 ATR4 deep), E3 an H4 double top/bottom
 (agreed def). Wait = 2 or more of them within 5 days. Waves counted from the D1 Dow turn point (extreme before the D1 flip)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
P2=json.load(open(f'{SP}/long20/ptl_H4_1.0_0.json'))['H4']
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
CL=float(sys.argv[1]) if len(sys.argv)>1 else 0.3; NB=int(sys.argv[2]) if len(sys.argv)>2 else 2
def clear(v,i,lv):
    """H4 bar i clearly beyond level lv against v: close CL ATR beyond, or NB closes in a row beyond"""
    a=A4[i]; return v*(Hc[i]-lv)<-CL*a or (i>=NB-1 and all(v*(Hc[i-q]-lv)<0 for q in range(NB)))
def e1(v,t,back=5*1440):
    for r in P2:
        if r[6]!=v or r[4]>t or r[0]>t or r[1]<t-back-30*1440: continue
        i0,i1=HJ.searchsorted(max(r[4],t-back)),HJ.searchsorted(t,'right')
        for i in range(i0,i1):
            if clear(v,i,r[3]+(r[5]-r[3])/(r[4]-r[2])*(HJ[i]-240-r[2])): return True
    return False
P4=DW['H4']['piv']
def clean_fort(v,t):
    """latest H4 swing low (buy) known by t whose pullback from the high before it was >= 1 ATR4"""
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    for k in range(len(P)-1,0,-1):
        r=P[k]
        if r[1]!=-v: continue
        prev=[q for q in P[:k] if q[1]==v]
        if prev and v*(prev[-1][3]-r[3])>=1.0*A4[HJ.searchsorted(r[2])]: return r
    return None
def e2(v,t,back=5*1440):
    r=clean_fort(v,t-back)
    if not r: return False
    i0,i1=HJ.searchsorted(t-back),HJ.searchsorted(t,'right')
    return any(clear(v,i,r[3]) for i in range(i0,i1))
def e3(v,t,back=5*1440): return bool(dbl(-v,t,back))
def waves(tf,t):
    """wave number since the D1 Dow turn point: the extreme before the latest D1 flip, then count alternating pivots of tf"""
    S=DW['D1']['st']; k=SK['D1'].searchsorted(t,'right')-1; tr=S[k][1]
    while k>0 and S[k-1][1]==tr: k-=1
    tflip=S[k][0]; P=[r for r in DW['D1']['piv'][:PK['D1'].searchsorted(tflip,'right')] if r[1]==-tr]
    if not P: return tr,None
    org=P[-1][2]
    Q=[r for r in DW[tf]['piv'][:PK[tf].searchsorted(t,'right')] if r[2]>org]
    thr={'D1':1.0,'H4':2.0}[tf]; d=tr; ext=None; n=1        # zigzag on the pivots: a new wave when price turns thr*ATR from the extreme
    for r in Q:
        A=(AD[DJ.searchsorted(r[2])-1] if tf=='D1' else A4[HJ.searchsorted(r[2])-1])*thr
        if ext is None: ext=r[3]; continue
        if d*(r[3]-ext)>0: ext=r[3]
        elif d*(ext-r[3])>=A: n+=1; d=-d; ext=r[3]
    return tr,n
def vstart(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][0] if p else t-5*1440
def sig(v,t,since=None):
    back=min(5*1440,t-(since if since is not None else vstart(t-1)))
    if back<=0: return (False,False,False)
    return (e1(v,t,back),e2(v,t,back),e3(v,t,back))
# 1) at the user's wait marks and direct switches
rows=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,_) in enumerate(E):
        if not k: continue
        pv=E[k-1][1]
        if pv==0 or v==pv: continue
        x=sig(pv,t+240,E[k-1][0]); d1=waves('D1',t); h4=waves('H4',t)
        rows.append(dict(when=f(t),前=('買' if pv>0 else '売'),次=('様子見' if v==0 else '反対'),推進TL=x[0],きれいな砦=x[1],ダブル=x[2],重なり=sum(x),
                         日足=('同' if d1[0]==pv else '逆'),日足の波=d1[1],H4の波=h4[1]))
W=pd.DataFrame(rows); print(W.to_string(index=False)); print('2 つ以上:',(W.重なり>=2).sum(),'/',len(W),'  1 つ以上:',(W.重なり>=1).sum())
# 2) false alarms: during a view, how often does the rule fire without a change within 2 days
fa=hit=0; fires=[]
for name,a,b in WIN:
    lastfire=-1e9
    for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=HJ[i]; u=uview(t)
        if u not in(1,-1) or t-lastfire<3*1440: continue
        if sum(sig(u,t))>=2:
            lastfire=t; ch=any(e[1]!=u for e in EV if t-1440<=e[0]<=t+2*1440); fires.append(dict(when=f(t),目線=u,変えた=ch))
F=pd.DataFrame(fires); print('ルールが鳴った回数',len(F),'うち 2 日以内にあなたも変えた',F.変えた.sum())
print(F.to_string(index=False))
