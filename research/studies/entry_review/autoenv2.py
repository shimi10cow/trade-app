"""H4 efficiency / compression / Dow flips, D1 flips (range-ness), weekly flips for the auto-view candidates."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/autoenv.py').read().split("rows=[dict")[0]
exec(src)
C=json.load(open(f'{SP}/long20/env_{Y}.json'))
X4=F['H4']
def nflips(tf,t,days):
    T,S=STc[tf]; m=(T>t-days*1440)&(T<=t); idx=np.nonzero(m)[0]
    return int(sum(1 for i in idx if i>0 and S[i]!=S[i-1]))
# weekly Dow from weekly pivots: trend flips when close breaks the last confirmed pivot against the trend
def wflips(t,weeks=52):
    wi=WJ.searchsorted(t,'right')-1; tr=0; n=0; lastH=lastL=None; k=0
    piv=[(ii,kk,p) for (ii,kk,p) in WP]
    for w in range(max(0,wi-weeks-30),wi):
        while k<len(piv) and piv[k][0]+2<=w: 
            if piv[k][1]==1: lastH=piv[k][2]
            else: lastL=piv[k][2]
            k+=1
        c=W.c.values[w]; nt=tr
        if lastH is not None and c>lastH: nt=1
        if lastL is not None and c<lastL: nt=-1
        if nt!=tr and tr!=0 and w>=wi-weeks: n+=1
        tr=nt
    return n,tr
def h4(s,t):
    i=X4.J.searchsorted(t,'right')-1; c=X4.c.values; a=X4.atr.values[i]
    hh=X4.h.values[max(0,i-30):i+1].max(); ll=X4.l.values[max(0,i-30):i+1].min()
    wf,wt=wflips(t)
    return dict(h4er=round(er(c[max(0,i-40):i+1]),2),h4er20=round(er(c[max(0,i-20):i+1]),2),h4dens=round((hh-ll)/a,1),
                h4flips=nflips('H4',t,20),d1flips=nflips('D1',t,120),wflips=wf,wtrend_with=(wt==s))
rows=[dict(r,**h4(r['s'],r['t'])) for r in C]
json.dump(rows,open(f'{SP}/long20/env2_{Y}.json','w'),default=float,ensure_ascii=False); print(Y,len(rows))
