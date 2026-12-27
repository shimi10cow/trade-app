"""Same auto candidates, different stops: last 4 h extreme (now), last 24 h extreme, the M15 swing beyond the pullback, fixed 1 ATR4."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/autoyear.py').read().split("rows=[]")[0]
exec(src)
Y=sys.argv[4]; C=json.load(open(f'{SP}/long20/{sys.argv[5]}_{Y}.json'))
def tr(s,t,st,days=10):
    j=MJ.searchsorted(t,'right')-1; e=Mc[j]; R=s*(e-st)
    if R<=0: return (np.nan,np.nan,np.nan)
    k1=MJ.searchsorted(t+days*1440); adv=(Ml if s>0 else Mh)[j+1:k1]; fav=(Mh if s>0 else Ml)[j+1:k1]
    hs=np.nonzero(s*(adv-st)<=0)[0]; iS=hs[0] if len(hs) else len(adv)
    def first(mm):
        h=np.nonzero(s*(fav-e)>=mm*R)[0]; return 1 if len(h) and h[0]<iS else 0
    return (first(2),first(3),R/atr4(t))
out=[]
for r in C:
    s,t=r['s'],r['t']; a=atr4(t); j=MJ.searchsorted(t,'right')-1; e=Mc[j]
    v={'4時間':ext(s,t,240)-s*0.2*a,'24時間':ext(s,t,1440)-s*0.2*a,'固定1ATR':e-s*a,'固定1.5ATR':e-s*1.5*a}
    row=dict(year=Y,s=s,t=t)
    for k,st in v.items(): x=tr(s,t,st); row[k+'_r2'],row[k+'_r3'],row[k+'_R']=x
    out.append(row)
json.dump(out,open(f'{SP}/long20/stop_{sys.argv[5]}_{Y}.json','w'),default=float); print(Y,len(out))
