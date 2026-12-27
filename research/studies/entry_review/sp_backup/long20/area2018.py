"""Round 2010c: R-based outcome, H4 counter TL, D1 context, area-dependent skip rules."""
import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/four2010.py').read().split("rows=[]\ndef add")[0])
M=F['M15']; MJ=M.J.values; Mh=M.h.values; Ml=M.l.values; Mc=M.c.values
def trade(s,t,buf=0.2,days=10):
    """enter at close of the bar ending t, stop beyond the last-4h pullback extreme (+buf ATR4). Returns R hit order and MFE in R."""
    j=MJ.searchsorted(t,'right')-1; e=Mc[j]; st=ext(s,t)-s*buf*atr4(t); R=s*(e-st)
    if R<=0: return dict(R_atr=np.nan,mfe=np.nan,r2=np.nan,r3=np.nan)
    k1=MJ.searchsorted(t+days*1440); hh=Mh[j+1:k1]; ll=Ml[j+1:k1]
    adv=(ll if s>0 else hh); fav=(hh if s>0 else ll)
    hitS=np.nonzero(s*(adv-st)<=0)[0]; iS=hitS[0] if len(hitS) else len(adv)
    mfe=(s*(fav[:iS]-e)).max()/R if iS>0 else 0.0
    def first(m):
        h=np.nonzero(s*(fav-e)>=m*R)[0]; return 1 if len(h) and h[0]<iS else 0
    return dict(R_atr=round(R/atr4(t),2),mfe=round(mfe,1),r2=first(2),r3=first(3))
def h4_counter_tl(s,t):
    """the H4 auto propulsion line of the OTHER side (sell -> rising line): 'alive' if one is live now, 'broken' if the latest one broke"""
    L=[r for r in PT['H4'] if r[6]==-s and r[0]<=t]
    if not L: return 'なし'
    if any(r[0]<=t<r[1] for r in L): return '生きている'
    last=max(L,key=lambda r:r[0]); return '割れた' if last[7] and last[7]<=t else 'なし'
def d1info(s,t):
    st=DW['D1']['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1
    if i<0: return dict(d1same=np.nan,d1drops=np.nan)
    same=st[i][1]==s
    if not same: return dict(d1same=False,d1drops=np.nan)
    k=i
    while k>0 and st[k-1][1]==s: k-=1
    o=st[k][3]; best=None; n=0
    for r in known(PV4,t):
        if r[2]<o or r[1]!=s: continue
        if best is None or s*(r[3]-best)>0: best=r[3]; n+=1
    return dict(d1same=True,d1drops=n)
def feat(s,t):
    r=late(s,t); f=dict(drops=drops(s,t),d=round(r['d'],1),lean=bool([x for x in lean(s,t) if 'の戻り' in x]),counter=counter_open(s,t),h4ctl=h4_counter_tl(s,t))
    f.update(d1info(s,t)); f.update(trade(s,t)); return f
rows=[]
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    k=LAB.get(g(dd['t'])[:8],'?'); rows.append(dict(grp=k if k in('OK','遅い') else 'その他の入らない',when=g(dd['t']),s=dd['s'],t=dd['t']+15,**feat(dd['s'],dd['t']+15)))
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); rows.append(dict(grp='▲▼',when=g(o['t1']),s=s,t=te,**feat(s,te)))
# broad candidates (no stage / skip filters)
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1); last={1:-1e9,-1:-1e9}
for j in range(len(XJ)):
    t=XJ[j]+15
    if not(A0<=t<min(A1,RT)): continue
    s=view(t)
    if not s or t-last[s]<1440 or not trig2(s,t,-0.5,0) or pushed(s,t)<1.0: continue
    r=late(s,t)
    if not(r['d']<=1.0 or ptl_ctx(s,t,48)): continue
    last[s]=t
    if any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for o in marks): continue
    rows.append(dict(grp='候補',when=g(t),s=s,t=t,**feat(s,t)))
R=pd.DataFrame(rows); R.to_json(f'{SP}/long20/area2018.json',orient='records',force_ascii=False)
pd.set_option('display.width',250)
print(R.drop(columns=['t']).sort_values(['grp','when']).to_string(index=False))
