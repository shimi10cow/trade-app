"""Round 6 from the 2018 notes: (A) a strong, fast pullback needs the H1 correction line broken first, (B) don't buy below an H4 low
that the pullback broke and has not reclaimed (sell: mirror), (C) stop beyond the last H1 swing (the user's 'hold' level)."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/autoyear.py').read().split("rows=[]")[0]
exec(src)
Y=sys.argv[4]; inp=sys.argv[5] if len(sys.argv)>5 else 'f5'; C=json.load(open(f'{SP}/long20/{inp}_{Y}.json'))
PV1K=np.array([r[4] for r in PV1]); PV4K=np.array([r[4] for r in PV4]); HJ=H1.J.values+60
def pull(s,t):
    """last 48 h on H1: leg extreme (high for a buy), then the pullback extreme after it; speed in ATR4 per hour, and whether the
    H1 correction line broke toward s after the pullback extreme"""
    i1=HJ.searchsorted(t,'right'); i0=max(0,i1-48); hi=H1.h.values[i0:i1]; lo=H1.l.values[i0:i1]
    if len(hi)<4: return dict(speed=np.nan,h1ctl_after=False)
    if s>0: k=hi.argmax(); kk=k+lo[k:].argmin(); dep=hi[k]-lo[kk]
    else:   k=lo.argmin(); kk=k+hi[k:].argmax(); dep=hi[kk]-lo[k]
    a=atr4(t); hrs=max(1,kk-k); tlow=HJ[i0+kk]
    return dict(speed=round(dep/a/hrs,3),depth=round(dep/a,2),h1ctl_after=bool(((CT1[s]>tlow)&(CT1[s]<=t)).any()),
                m15turn_after=bool(((FL15[s]>tlow)&(FL15[s]<=t)).any()) )
def broken_level(s,t,days=30):
    """an H4 swing low (buy) known before the pullback, closed below by H4 during the last 3 days and not reclaimed now"""
    j=MJ.searchsorted(t,'right')-1; now=Mc[j]
    P=[r for r in PV4[:PV4K.searchsorted(t,'right')] if r[1]==-s and r[2]>=t-days*1440]
    X4=F['H4']; i1=X4.J.searchsorted(t-240,'right'); i0=X4.J.searchsorted(t-3*1440); cl=X4.c.values[i0:i1]
    for r in P:
        if r[4]>t-3*1440: continue
        if len(cl) and (s*(cl-r[3])<0).any() and s*(now-r[3])<0: return True
    return False
def h1stop(s,t,days=10):
    j=MJ.searchsorted(t,'right')-1; e=Mc[j]; a=atr4(t)
    P=[r for r in PV1[:PV1K.searchsorted(t,'right')][-10:] if r[1]==-s and s*(e-r[3])>0.2*a]
    if not P: return {}
    st=P[-1][3]-s*0.1*a; R=s*(e-st)
    k1=MJ.searchsorted(t+days*1440); adv=(Ml if s>0 else Mh)[j+1:k1]; fav=(Mh if s>0 else Ml)[j+1:k1]
    hs=np.nonzero(s*(adv-st)<=0)[0]; iS=hs[0] if len(hs) else len(adv)
    def first(mm):
        h=np.nonzero(s*(fav-e)>=mm*R)[0]; return 1 if len(h) and h[0]<iS else 0
    return dict(h1_R=round(R/a,2),h1_r2=first(2),h1_r3=first(3),h1_mfe=round((s*(fav[:iS]-e)).max()/R,1) if iS>0 else 0.0)
rows=[dict(r,**pull(r['s'],r['t']),broken=broken_level(r['s'],r['t']),**h1stop(r['s'],r['t'])) for r in C]
json.dump(rows,open(f'{SP}/long20/f6{"" if inp=="f5" else "_"+inp}_{Y}.json','w'),default=float); print(Y,len(rows))
