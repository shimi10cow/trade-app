"""Round 2010b: new trigger (M15 CTL 48 bars / 0.6 ATR, M15 Dow turn, H1 CTL) + a pullback condition: since the user's view turned
to s, price first went PUSH ATR4 beyond the current pullback extreme (that peak is before the last 4 h), i.e. this is a pullback."""
import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/y2010.py').read().split("g=lambda t:")[0])
import datetime; g=lambda t:datetime.datetime.utcfromtimestamp(t*60).strftime('%y-%m-%d %H:%M')
X=F['M15']; J=X.J.values
CTn={s:np.array(J[ctl(X,s,48,depth=0.6)])+15 for s in (1,-1)}; H1=F['H1']; CT1={s:np.array(H1.J.values[ctl(H1,s,40)])+60 for s in (1,-1)}
def trig2(s,t,lo,hi): return any((((E[s]-t)/60>=lo)&((E[s]-t)/60<=hi)).any() for E in (CTn,FL15,CT1))
def vstart(t):
    v=None
    for o in V:
        if o['t1']<=t: v=o
    return v['t1'] if v else None
def pushed(s,t,win=240):
    t0=vstart(t)
    if t0 is None: return 0
    i0=J.searchsorted(t0); i1=J.searchsorted(t-win,'right'); j=J.searchsorted(t,'right')
    if i1<=i0: return 0
    e=ext(s,t,win); pk=(X.h.values[i0:i1].max()-e) if s>0 else (e-X.l.values[i0:i1].min())
    return pk/atr4(t)
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
print('▲▼ の押しの大きさ（目線を変えてから、4 時間前までに付けた高値と今の押しの安値の差、H4 ATR）')
P=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); P.append(pushed(s,te))
print(' '.join(f'{p:.1f}' for p in P))
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1)
for th in (0.5,1.0,1.5,2.0):
    rec=sum(p>=th for p in P)
    cand=[]; last={1:-1e9,-1:-1e9}
    for j in range(len(X)):
        t=J[j]+15
        if not(A0<=t<min(A1,RT)): continue
        s=view(t)
        if not s or t-last[s]<1440 or not trig2(s,t,-0.5,0): continue
        na,nu=near_auto(s,t),near_user(s,t)
        if not(na or nu) or pushed(s,t)<th: continue
        last[s]=t; cand.append((s,t,na,nu))
    hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
    cov=sum(any(abs(c[1]-o['t1'])<=12*60 and c[0]==(1 if o['type']=='pb' else -1) for c in cand) for o in marks)
    nm=[outcome(s,t) for s,t,_,_ in cand if not hit(t,s)]
    print(f'押し ≥{th}: ▲▼ が満たす {rec}/{len(marks)} | 候補 {len(cand)} 回、▲▼ を拾えた {cov}/{len(marks)} | 重ならない {len(nm)} 回 5日 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}')
    json.dump([[int(s),int(t),na,nu] for s,t,na,nu in cand],open(f'{SP}/long20/cand2010_p{th}.json','w'))
