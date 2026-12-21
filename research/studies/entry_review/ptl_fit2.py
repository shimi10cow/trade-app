import sys,json,itertools,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit.py').read().split('VAR=')[0])
def auto2(s,te,tfs,span,gap,minsl,choose,keep_broken,cut):
    X=F['H1']; J=X.J.values; j=np.searchsorted(J,te,'right')-1; A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    L=pivots(tfs,te,-s,span)
    if len(L)<2: return None
    cl=X.c.values; hi=X.h.values if s>0 else -X.l.values; cands=[]
    for (ta,pa),(tb,pb) in itertools.combinations(L[-12:],2):
        if tb-ta<gap: continue
        sl=(pb-pa)/(tb-ta)*1440*s
        if sl<minsl*A4: continue
        ia,ib=np.searchsorted(J,ta),np.searchsorted(J,tb)
        if not ((hi[ib+1:j+1]>(hi[ia:ib+1].max())).any()): continue
        line=lambda t,ta=ta,pa=pa,tb=tb,pb=pb: pa+(pb-pa)/(tb-ta)*(t-ta)
        if cut and any(s*p<s*line(t)-0.3*A4 for t,p in L if ta<t<tb): continue
        xs=np.arange(ib+1,j+1); br=bool(len(xs) and ((s*cl[xs])<(s*line(J[xs])-0.3*A4)).any())
        if br and not keep_broken: continue
        cands.append(dict(ta=ta,tb=tb,line=line,touch=sum(abs(p-line(t))<=0.3*A4 for t,p in L if t>=ta),sl=sl/A4,br=br))
    if not cands: return None
    key={'touch':lambda c:(c['touch'],c['tb']),'newest':lambda c:(c['tb'],c['touch']),'newest_flat':lambda c:(c['tb'],-c['sl']),'lowest_a':lambda c:(c['tb'],-s*0+(-c['ta']))}[choose]
    return max(cands,key=key)
# propulsion lines only: lows rising (buy) / highs falling (sell) AND drawn in that direction's H4 trend for H1 lines; H4/D1 lines all
P=[(l,s,te) for l,s,te in U if l['tf'] in('H4','D1') or trend4(te)==s]
print('推進TLとして扱う線',len(P),'（H4/D1',sum(l['tf'] in('H4','D1') for l,_,_ in P),'）')
res=[]
for big in ('H4','H1'):
    S=[(l,s,te) for l,s,te in P if (l['tf'] in('H4','D1'))==(big=='H4')]
    for tfs in ([('H4',),('H4','H1')] if big=='H4' else [('H1',),('H1','M15')]):
        for gap in ([2*1440,1*1440] if big=='H4' else [0.5*1440,0.25*1440]):
            for minsl in (0.1,0.2,0.4):
                for ch in ('touch','newest','newest_flat'):
                    for kb in (False,True):
                        for cut in (False,True):
                            span=(60 if big=='H4' else 15)*1440
                            n=sum(ok(l,auto2(s,te,tfs,span,gap,minsl,ch,kb,cut),te) for l,s,te in S)
                            res.append((big,n,len(S),'+'.join(tfs),gap/1440,minsl,ch,'割れも候補' if kb else '割れは除く','間の山谷を切らない' if cut else ''))
for big in ('H4','H1'):
    r=sorted([x for x in res if x[0]==big],key=lambda x:-x[1])[:5]
    for x in r: print(x)
