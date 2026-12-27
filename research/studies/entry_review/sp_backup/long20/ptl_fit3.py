import sys,json,itertools,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit2.py').read().split('res=[]')[0])
DWt={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['st'] for tf in ('H4','H1')}
def tstart(tf,t,s):
    st=DWt[tf]; k=np.searchsorted([r[0] for r in st],t,'right')-1
    if k<0 or st[k][1]!=s: return None
    while k>0 and st[k-1][1]==s: k-=1
    return st[k][3]          # anchor of the protected low when the trend began
def hull(s,te,tfs,origin_tf,back,gap,recent_ok):
    A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]; span=(60 if origin_tf=='H4' else 15)*1440
    L=pivots(tfs,te,-s,span)
    if len(L)<2: return None
    t0=tstart(origin_tf,te,s)
    pool=[x for x in L if (t0 is None or x[0]>=t0-back)]
    if len(pool)<2: pool=L
    o=min(pool,key=lambda x:s*x[1])                       # origin = lowest low (buy) of the leg
    later=[x for x in L if x[0]-o[0]>=gap]
    if not later: return None
    b=min(later,key=lambda x:s*(x[1]-o[1])/(x[0]-o[0]))   # flattest line from the origin that keeps every later low above it
    line=lambda t: o[1]+(b[1]-o[1])/(b[0]-o[0])*(t-o[0])
    return dict(line=line,ta=o[0],tb=b[0])
for big in ('H4','H1'):
    S=[(l,s,te) for l,s,te in P if (l['tf'] in('H4','D1'))==(big=='H4')]
    best=[]
    for tfs in ([('H4',),('H4','H1')] if big=='H4' else [('H1',),('H1','M15')]):
        for otf in ('H4','H1'):
            for back in (0,2*1440,5*1440):
                for gap in ((1*1440,2*1440) if big=='H4' else (0.25*1440,0.5*1440)):
                    n=sum(ok(l,hull(s,te,tfs,otf,back,gap,True),te) for l,s,te in S)
                    best.append((n,len(S),'+'.join(tfs),'起点='+otf+'の転換以降',f'さかのぼり{back/1440:.0f}日',f'間隔≥{gap/1440:.2g}日'))
    print(big); [print(' ',x) for x in sorted(best,key=lambda x:-x[0])[:4]]
