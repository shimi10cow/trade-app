"""(1) H4 stage and return level counted from the user's view mark, not the auto H4 Dow.
(2) M15 ABC trigger (CHART_READING 5-4): against the trend M15 makes L0 -> H1 -> L2 (L2 above L0) -> H3, then a close beyond L2 -> go,
stop beyond H3. Mirrored for buys."""
import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/push2010.py').read().split("marks=sorted")[0])
WN=json.load(open(f'{SP}/db7/whynot.json'))
# ---- (1) from the view
PV4=DW['H4']['piv']
def h4view(s,t):
    tv=vstart(t)
    if tv is None: return np.nan,np.nan
    P={}
    for r in PV4:
        if r[4]>t: break
        P[r[0]]=r
    pb=[r for r in P.values() if r[1]==-s and r[2]>=tv]                # H4 pullback extremes since the view turned
    X4=F['H4']; i0=X4.J.searchsorted(tv); i1=X4.J.searchsorted(t,'right')
    lvl=pb[-1][3] if pb else (X4.h.values[i0:i1].max() if s<0 else X4.l.values[i0:i1].min())   # the H4 return level (or the origin)
    return len(pb), abs(lvl-ext(s,t))/atr4(t)
# ---- (2) ABC on M15 pivots
PV=DW['M15']['piv']; Xc=F['M15'].c.values; XJ=F['M15'].J.values
def abc_events():
    ev={1:[],-1:[]}; seq=[]; P={}
    known=sorted(PV,key=lambda r:r[4]); k=0; armed={1:None,-1:None}
    for i in range(len(XJ)):
        t=XJ[i]+15
        while k<len(known) and known[k][4]<=t:
            r=known[k]; P[r[0]]=r; k+=1
            seq=sorted(P.values(),key=lambda r:r[2])[-6:]
            for s in (1,-1):                       # s = direction we want to trade; the correction runs against it
                c=[r for r in seq]
                # sell (s=-1): lows rising inside an up-correction: L0(-1) H1(+1) L2(-1, above L0) H3(+1)
                if len(c)>=4 and [r[1] for r in c[-4:]]==[s,-s,s,-s] and -s*(c[-2][3]-c[-4][3])>0:
                    armed[s]=(c[-2][3],c[-1][3],c[-1][2])
        for s in (1,-1):
            a=armed[s]
            if a and s*(Xc[i]-a[0])>0: ev[s].append((t,a[1])); armed[s]=None
    return ev
ABC=abc_events()
ABCt={s:np.array([e[0] for e in ABC[s]]) for s in (1,-1)}
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
days=(A1-A0)/1440
for lo,hi in ((-4,0.25),(-2,0.5),(-8,0.25)):
    n=0
    for o in marks:
        s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); d=(ABCt[s]-te)/60; n+=((d>=lo)&(d<=hi)).any()
    print(f'M15 ABC 窓 {lo:+}〜{hi:+}h：▲▼ {n}/{len(marks)}（1日 {sum(((ABCt[s]>=A0)&(ABCt[s]<A1)).sum() for s in (1,-1))/days:.1f} 回）')
st=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    for t,h3 in ABC[s]:
        if -4*60<=t-te<=15: j=XJ.searchsorted(t,'right')-1; st.append(abs(h3-Xc[j])/atr4(t))
print('▲▼ と重なる ABC の損切り幅（H4 ATR）', ' '.join(f'{x:.2f}' for x in st))
# ---- groups with the view-based H4
import pandas as pd
G={'▲▼':[],'入ってもよい':[],'入らない':[]}
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); w,d=h4view(s,te); G['▲▼'].append(dict(w=w,d=d))
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    nt=dd.get('note') or ''; w,d=h4view(dd['s'],dd['t']+15); G['入らない' if ('遅い' in nt or '厳しい' in nt) else '入ってもよい'].append(dict(w=w,d=d))
print('\n目線から数えた H4')
for g,R in G.items():
    R=pd.DataFrame(R); print(f"  {g}({len(R)}): 押しの数 中央 {R.w.median():.0f}（2 以下 {(R.w<=2).sum()}）、H4 の戻り高値（押し安値）までの距離 中央 {R.d.median():.1f}ATR（1.5 以内 {(R.d<=1.5).sum()}）")
for W,D in ((2,1.5),(2,1.0),(3,1.5),(1,1.5)):
    rule=lambda r: r['w']<=W or r['d']<=D
    print(f"  ルール 押し{W}回以内 か 戻り高値から{D}ATR以内：" + ' / '.join(f"{g} {sum(bool(rule(r)) for r in R)}/{len(R)}" for g,R in G.items()))
json.dump({str(s):[[int(t),float(h)] for t,h in ABC[s]] for s in (1,-1)},open(f'{SP}/long20/abc2010.json','w'))
print('\n候補の絞り込み（▲▼ と重ならない所の 5 日の成績）')
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1)
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
rule=lambda w,d: w<=2 or d<=1.5
def scan(trigf,name):
    cand=[]; last={1:-1e9,-1:-1e9}
    for j in range(len(XJ)):
        t=XJ[j]+15
        if not(A0<=t<min(A1,RT)): continue
        s=view(t)
        if not s or t-last[s]<1440 or not trigf(s,t): continue
        if pushed(s,t)<1.0: continue
        na,nu=near_auto(s,t),near_user(s,t)
        if not(na or nu): continue
        last[s]=t; cand.append((s,t))
    cov=sum(any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for s,t in cand) for o in marks)
    for use in (False,True):
        C2=[(s,t) for s,t in cand if (not use) or rule(*h4view(s,t))]
        nm=[outcome(s,t) for s,t in C2 if not hit(t,s)]; cv=sum(any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for s,t in C2) for o in marks)
        print(f"  {name}{' ＋段階ルール' if use else ''}: 候補 {len(C2)}、▲▼ を拾えた {cv}/{len(marks)}、重ならない {len(nm)} 回 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}")
scan(lambda s,t: trig2(s,t,-0.5,0),'今のきっかけ')
scan(lambda s,t: bool(((ABCt[s]>t-30)&(ABCt[s]<=t)).any()),'M15 ABC')
