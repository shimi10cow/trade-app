"""Break-rule variants for the auto propulsion lines (H4/H1), compared on the user's wait marks vs ordinary in-view time."""
import json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/viewline.py').read().split("rows=[]")[0])
BAR={}
for tf,rule,mins in (('H4','4h',240),('H1','1h',60)):
    X=m.resample(rule).agg(agg).dropna(); J=server_to_jst_min(pd.DatetimeIndex(X.index))+mins
    tr=np.maximum(X.h-X.l,np.maximum(abs(X.h-X.c.shift()),abs(X.l-X.c.shift()))); BAR[tf]=(J,X.o.values,X.c.values,tr.rolling(14).mean().values)
LIM={'H4':40*1440,'H1':10*1440}
def brk(tf,r,nxt,mode):
    J,o,c,A=BAR[tf]; s=r[6]; i0=J.searchsorted(r[4]+1); i1=J.searchsorted(min(nxt,r[4]+LIM[tf]))
    run=0
    for i in range(i0,i1):
        v=r[3]+(r[5]-r[3])/(r[4]-r[2])*(J[i]-r[2]); body=(max(o[i],c[i])-v) if s>0 else (v-min(o[i],c[i]))   # <0: whole body beyond
        cl=s*(c[i]-v)
        if mode=='今（実体が丸ごと 1 本）' and body<0: return J[i]
        if mode=='実体が 0.2ATR 以上向こう' and body<-0.2*A[i]: return J[i]
        if mode=='終値が 2 本続けて向こう':
            run=run+1 if cl<0 else 0
            if run>=2: return J[i]
        if mode=='終値 0.3ATR 以上・2 本続けて':
            run=run+1 if cl<-0.3*A[i] else 0
            if run>=2: return J[i]
    return None
MODES=['今（実体が丸ごと 1 本）','実体が 0.2ATR 以上向こう','終値が 2 本続けて向こう','終値 0.3ATR 以上・2 本続けて']
B={}
for tf in ('H4','H1'):
    L=PT[tf]
    for mode in MODES:
        out=[]
        for k,r in enumerate(L):
            nx=[q[0] for q in L[k+1:k+30] if q[6]==r[6] and q[0]>r[0]]
            # a newer section replaces the line only if the line was not broken under the CURRENT rule first
            nxt=nx[0] if nx else r[4]+LIM[tf]
            if r[7] and nx: nxt=max(nxt, r[4]+LIM[tf]) if mode!=MODES[0] else nxt
            b=brk(tf,r,nxt,mode)
            if b: out.append((b,r[6]))
        B[(tf,mode)]=out
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
def hit(tf,mode,v,t,back): return any(s==v and t-back<b<=t for b,s in B[(tf,mode)])
waits=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,_) in enumerate(E):
        if v==0 and k and E[k-1][1]!=0: waits.append((t,E[k-1][1]))
ordinary=[(t,uview(t)) for name,a,b in WIN for t in range(a,b,240) if uview(t) in(1,-1)]
span=sum((b-a) for _,a,b in WIN)/1440/7
for tf,back in (('H4',5*1440),('H1',2*1440)):
    for mode in MODES:
        nb=sum(1 for b,s in B[(tf,mode)] if any(a<=b<=c for _,a,c in WIN))
        w=sum(hit(tf,mode,v,t,back) for t,v in waits); o=np.mean([hit(tf,mode,v,t,back) for t,v in ordinary])
        print(f"{tf} {mode:18s} 割れ 週 {nb/span:.1f} 回 ｜ 様子見の印の前に割れ {w}/{len(waits)} ｜ 普通の時間 {o*100:.0f}%")
