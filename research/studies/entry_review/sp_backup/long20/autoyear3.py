"""Other years with an automatic view (no marks): view = H4 Dow when D1 Dow agrees. Candidates as in 2010 (trigger, push 1 ATR4,
place = H4 return within 1 ATR4 or propulsion-line context 48 h), each with stage (H1 updates since H4 trend start), retracement, R outcome."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep2010.py').read().split("R=pd.read_json")[0]
exec(src)
STc={tf:(np.array([r[0] for r in DW[tf]['st']]),np.array([r[1] for r in DW[tf]['st']])) for tf in DW}
def trend(tf,t):
    T,S=STc[tf]; i=T.searchsorted(t,'right')-1; return int(S[i]) if i>=0 else 0
WE=json.load(open(f'{SP}/long20/d1wide.json'))
_E=sorted([(r[0],int(r[1])) for r in DW['D1']['st']]+[(e['wide_broken'],-e['side']) for e in WE])   # (time, bias): Dow says r[1]; a wide line of side y broken says -y
_ET=np.array([e[0] for e in _E]); _EB=np.array([e[1] for e in _E])
def d1bias(t):
    i=_ET.searchsorted(t,'right')-1; return int(_EB[i]) if i>=0 else 0
def view(t):
    a=trend('H4',t); return a if a and d1bias(t)==a else 0
def vstart(t):
    s=view(t)
    if not s: return None
    T,S=STc['H4']; i=T.searchsorted(t,'right')-1
    while i>0 and S[i-1]==s: i-=1
    return int(T[i])
rows=[]; last={1:-1e9,-1:-1e9}
for j in range(len(XJ)):
    t=XJ[j]+15
    if not(A0<=t<A1): continue
    s=view(t)
    if not s or t-last[s]<1440 or not trig2(s,t,-0.5,0) or pushed(s,t)<1.0: continue
    r=late(s,t)
    if not(r['d']<=1.0 or ptl_ctx(s,t,48)): continue
    last[s]=t
    f=dict(year=sys.argv[4],when=g(t),s=s,t=t,drops=drops(s,t),d=round(r['d'],1)); f.update(deep(s,t)); f.update(trade(s,t)); rows.append(f)
json.dump(rows,open(f'{SP}/long20/auto3_{sys.argv[4]}.json','w'),default=float)
print(sys.argv[4],len(rows))
