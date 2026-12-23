"""Round 5 on the auto-view candidates: (1) positions piled up before the H4 turn, (2) horizontal fort from H4 swings,
(3) the user's stop (last M15 swing) and a structural target (next H4 swing), (4) wide lines on H4/H1."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/autoyear.py').read().split("rows=[]")[0]
exec(src)
Y=sys.argv[4]; C=json.load(open(f'{SP}/long20/auto_{Y}.json'))
PTW=json.load(open(f'{SP}/review/data/ptlw_EURUSD.json'))
PV15=DW['M15']['piv']; PV15K=np.array([r[4] for r in PV15])
PV4K=np.array([r[4] for r in PV4])
def accum(s,t,days=30):
    T,S=STc['H4']; i=T.searchsorted(t,'right')-1
    if i<0 or S[i]!=s: return np.nan
    while i>0 and S[i-1]==s: i-=1
    tf=T[i]; P=[r for r in PV4[:PV4K.searchsorted(tf,'right')] if r[1]==s and r[2]>=tf-days*1440]
    n=0
    for a,b in zip(P[::-1][1:],P[::-1][:-1]):           # walk back: count consecutive 'against' steps (sell: lows rising)
        if s*(b[3]-a[3])<0: n+=1
        else: break
    return n
def fort(s,t,tol=0.3,days=120):
    e=ext(s,t); A=atr4(t); P=PV4[:PV4K.searchsorted(t,'right')]
    near=[r for r in P if r[2]>=t-days*1440 and abs(r[3]-e)<=tol*A and r[2]<t-240*2]
    return len(near),len({r[1] for r in near})==2
def wide_ctx(s,t,win=48,tol=0.5):
    A=atr4(t); i0=H1.J.searchsorted(t-win*60); i1=H1.J.searchsorted(t-60,'right'); J1=H1.J.values[i0:i1]; ex=(H1.l.values if s>0 else H1.h.values)[i0:i1]
    out=[]
    for tf in ('D1','H4','H1'):
        for r in PTW[tf]:
            if r[6]!=s or not(r[0]<=t<r[1]): continue
            mm=J1>=r[0]
            if not mm.any(): continue
            v=r[3]+(r[5]-r[3])/(r[4]-r[2])*(J1[mm]-r[2])
            if (abs(ex[mm]-v)<=tol*A).any(): out.append(tf); break
    return out
def alt(s,t,days=10):
    j=MJ.searchsorted(t,'right')-1; e=Mc[j]; a=atr4(t)
    P=[r for r in PV15[:PV15K.searchsorted(t,'right')][-12:] if r[1]==-s and s*(e-r[3])>0]
    if not P: return {}
    st=P[-1][3]-s*0.1*a; R=s*(e-st)
    if R<=0.15*a: return dict(sw_R=R/a)
    k1=MJ.searchsorted(t+days*1440); adv=(Ml if s>0 else Mh)[j+1:k1]; fav=(Mh if s>0 else Ml)[j+1:k1]
    hs=np.nonzero(s*(adv-st)<=0)[0]; iS=hs[0] if len(hs) else len(adv)
    def first(lvl):
        h=np.nonzero(s*(fav-lvl)>=0)[0]; return 1 if len(h) and h[0]<iS else 0
    Q=[r for r in PV4[:PV4K.searchsorted(t,'right')] if r[1]==s and r[2]>=t-120*1440 and s*(r[3]-e)>0.5*R]
    tp=min(Q,key=lambda r:abs(r[3]-e))[3] if Q else None
    return dict(sw_R=round(R/a,2),sw_r2=first(e+s*2*R),sw_r3=first(e+s*3*R),tp_rr=round(s*(tp-e)/R,2) if tp else np.nan,tp_hit=first(tp) if tp else np.nan)
rows=[]
for r in C:
    s,t=r['s'],r['t']; n,both=fort(s,t)
    rows.append(dict(r,accum=accum(s,t),fort=n,fort_both=both,wide=','.join(wide_ctx(s,t)),ctx=','.join(ptl_ctx(s,t,48)),**alt(s,t)))
json.dump(rows,open(f'{SP}/long20/f5_{Y}.json','w'),default=float); print(Y,len(rows))
