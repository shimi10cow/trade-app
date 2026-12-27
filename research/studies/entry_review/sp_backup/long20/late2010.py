import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/abc2010.py').read().split("ABC=abc_events()")[0])
X4=F['H4']
def late(s,t):
    """stretch: how far the current H4 leg ran from the last H4 return level to its extreme (ATR4);
    pos: where price is now between that return level (0) and the leg extreme (1); legs: H4 pullbacks since the view"""
    tv=vstart(t)
    if tv is None: return dict(w=np.nan,run=np.nan,pos=np.nan,tot=np.nan)
    P={}
    for r in PV4:
        if r[4]>t: break
        P[r[0]]=r
    pb=[r for r in P.values() if r[1]==-s and r[2]>=tv]
    i0=X4.J.searchsorted(tv); i1=X4.J.searchsorted(t,'right')
    org=(X4.h.values[i0:i1].max() if s<0 else X4.l.values[i0:i1].min())
    lvl=pb[-1][3] if pb else org
    j0=X4.J.searchsorted(pb[-1][2]) if pb else i0
    ex=(X4.l.values[j0:i1].min() if s<0 else X4.h.values[j0:i1].max())
    a=atr4(t); now=F['M15'].c.values[F['M15'].J.searchsorted(t,'right')-1]
    run=abs(ex-lvl)/a; pos=(now-ex)/(lvl-ex) if lvl!=ex else np.nan
    return dict(w=len(pb),run=run,pos=pos,tot=abs(ex-org)/a,d=abs(lvl-ext(s,t))/a)
WN=json.load(open(f'{SP}/db7/whynot.json'))
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
import pandas as pd
G={'▲▼':[],'入ってもよい':[],'入らない':[]}
for o in marks:
    s=1 if o['type']=='pb' else -1; G['▲▼'].append(late(s,o['t1']+TFM.get(o.get('tf') or 'H1',60)))
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    nt=dd.get('note') or ''; r=late(dd['s'],dd['t']+15); r['id']=g(dd['t'])
    G['入らない' if ('遅い' in nt or '厳しい' in nt) else '入ってもよい'].append(r)
for k,R in G.items():
    R=pd.DataFrame(R); print(k,len(R)); print(R.round(2).to_string())
print('\n遅いの見分け（ルール案）')
for name,rule in (('前：押し2回以内 か 戻りから1.5',lambda r:r['w']<=2 or r['d']<=1.5),('新：押し1回以内 か 戻りから1.5',lambda r:r['w']<=1 or r['d']<=1.5),('新：押し1回以内 か 戻りから1.0',lambda r:r['w']<=1 or r['d']<=1.0)):
    print(' ',name,' / '.join(f"{k} {sum(bool(rule(r)) for r in R)}/{len(R)}" for k,R in G.items()))
print('\n場所を自動だけにする（自分の線を使わない）。押し 1ATR 以上、新しい段階ルール、▲▼ と重ならない所の 5 日の成績')
ABC=abc_events(); ABCt={s:np.array([e[0] for e in ABC[s]]) for s in (1,-1)}
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1)
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
stage=lambda r: r['w']<=1 or r['d']<=1.5
TR={'今のきっかけ':lambda s,t: trig2(s,t,-0.5,0),'M15 ABC':lambda s,t: bool(((ABCt[s]>t-30)&(ABCt[s]<=t)).any())}
PL={'自分の線か自動TL（前）':lambda s,t,r: near_user(s,t) or near_auto(s,t),
    '自動TLだけ':lambda s,t,r: near_auto(s,t),
    '自動TL か H4 の戻り（1ATR 以内）':lambda s,t,r: near_auto(s,t) or r['d']<=1.0,
    'H4 の戻りだけ（1ATR 以内）':lambda s,t,r: r['d']<=1.0}
for tn,tf in TR.items():
  for pn,pf in PL.items():
    cand=[]; last={1:-1e9,-1:-1e9}
    for j in range(len(XJ)):
        t=XJ[j]+15
        if not(A0<=t<min(A1,RT)): continue
        s=view(t)
        if not s or t-last[s]<1440 or not tf(s,t) or pushed(s,t)<1.0: continue
        r=late(s,t)
        if not stage(r) or not pf(s,t,r): continue
        last[s]=t; cand.append((s,t))
    cv=sum(any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for s,t in cand) for o in marks)
    hits=[outcome(s,t) for s,t in cand if hit(t,s)]; nm=[outcome(s,t) for s,t in cand if not hit(t,s)]
    al=[outcome(s,t) for s,t in cand]
    print(f"  {tn} × {pn}: 候補 {len(cand)}、▲▼ を拾えた {cv}/{len(marks)}、全部 +{np.nanmean([a for a,b in al]):.1f}/-{np.nanmean([b for a,b in al]):.1f}、重ならない {len(nm)} 回 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}")
