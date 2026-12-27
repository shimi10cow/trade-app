"""Other years with an automatic view (no marks): view = H4 Dow when D1 Dow agrees. Candidates as in 2010 (trigger, push 1 ATR4,
place = H4 return within 1 ATR4 or propulsion-line context 48 h), each with stage (H1 updates since H4 trend start), retracement, R outcome."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep2010.py').read().split("R=pd.read_json")[0]
exec(src)
STc={tf:(np.array([r[0] for r in DW[tf]['st']]),np.array([r[1] for r in DW[tf]['st']])) for tf in DW}
def trend(tf,t):
    T,S=STc[tf]; i=T.searchsorted(t,'right')-1; return int(S[i]) if i>=0 else 0
def view(t):
    a=trend('H4',t); return a if a and trend('D1',t)==a else 0
def vstart(t):
    s=view(t)
    if not s: return None
    T,S=STc['H4']; i=T.searchsorted(t,'right')-1
    while i>0 and S[i-1]==s: i-=1
    return int(T[i])
ABC=abc_events(); ABCt={q:np.array([e[0] for e in ABC[q]]) for q in (1,-1)}
_M=F['M15']; _MJ=_M.J.values+15; _ema=pd.Series(_M.c.values).ewm(span=20).mean().values
_H=F['H1']; _HJ=_H.J.values+60
def rec(E,t,mins): return bool(((E>t-mins)&(E<=t)).any())
def moment(s,t):
    j=_MJ.searchsorted(t,'right')-1; a=atr4(t); off=s*(_M.c.values[j]-ext(s,t))/a
    if not(0.7<=off<=1.8) or s*(_M.c.values[j]-_ema[j])<=0: return False
    i=_HJ.searchsorted(t,'right')-1
    if s*(_H.c.values[i]-_H.o.values[i])<=0: return False
    return rec(CTn[s],t,30) or rec(FL15[s],t,30) or rec(CT1[s],t,60) or rec(ABCt[s],t,120)
HOURS=sys.argv[5] if len(sys.argv)>5 else 'all'
rows=[]; last={1:-1e9,-1:-1e9}
for j in range(len(XJ)):
    t=XJ[j]+15
    if not(A0<=t<A1): continue
    s=view(t)
    if not s or t-last[s]<1440 or pushed(s,t)<1.0: continue
    if HOURS=='late' and (t//60)%24<15: continue
    if not moment(s,t): continue
    r=late(s,t)
    if not(r['d']<=1.0 or ptl_ctx(s,t,48)): continue
    last[s]=t
    f=dict(year=sys.argv[4],when=g(t),s=s,t=t,drops=drops(s,t),d=round(r['d'],1)); f.update(deep(s,t)); f.update(trade(s,t)); rows.append(f)
json.dump(rows,open(f'{SP}/long20/auto4{HOURS}_{sys.argv[4]}.json','w'),default=float)
print(sys.argv[4],len(rows))
