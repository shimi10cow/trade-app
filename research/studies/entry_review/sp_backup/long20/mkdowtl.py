"""12/25 user: a line drawn on H4 Dow points is an H4 line. Lines are built straight from each TF's own Dow pivots.
When a pivot b is confirmed (known), pair it with an earlier pivot a of the same kind (lows: a lower, rising line; highs: a higher,
falling line). Take the earliest a in the look window whose line a-b keeps every candle between: wicks may poke out up to TOLW x ATR,
bodies never (the user's way: 1st and 3rd point; if the 2nd breaks a lot, 2nd and 3rd). Kind: ptl if the line runs with that TF's Dow
trend at the time, else ctl. A line is on show from b's known time until the next line of the same direction (at most LIFE), or GRACE
after a whole body closes beyond it. argv: TOLW out_prefix"""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
TOLW,OUT=float(sys.argv[1]),sys.argv[2]
ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else ['M15','H1','H4','D1']
SAMEA=int(sys.argv[4]) if len(sys.argv)>4 else 0   # 12/25: 1 = a newer line ends an older one only when it is a redraw from the same 1st point
P={'M15':('15min',15,2*1440,180,4*1440),'H1':('1h',60,7*1440,720,10*1440),'H4':('4h',240,40*1440,2*1440,40*1440),'D1':('1D',1440,200*1440,7*1440,200*1440)}
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); res={'ptl':{},'ctl':{}}
for tf,(rule,bar,look,grace,life) in P.items():
    if tf not in ONLY: continue
    Y=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': Y=Y[Y.index.dayofweek<5]
    J=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); o,h,l,c=(Y[k].values for k in 'ohlc')
    pc=np.r_[c[0],c[:-1]]; A=pd.Series(np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))).ewm(alpha=1/14).mean().values
    D=json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')); piv=sorted([r for r in D['piv'] if r[4]],key=lambda r:r[4])
    ST=np.array([r[0] for r in D['st']]); TR=np.array([r[1] for r in D['st']])
    lines=[]; seen=[]
    for r in piv:
        kind,tb,pb,kn=r[1],r[2],r[3],r[4]; b=J.searchsorted(tb,'right')-1
        s=1 if kind<0 else -1                                   # +1 rising support from lows, -1 falling resistance from highs
        prev=[q for q in seen if q[1]==kind and tb-look<=q[2]<tb and s*(pb-q[3])>0]
        seen.append(r)
        y=l if s>0 else -h; yb=np.minimum(o,c) if s>0 else -np.maximum(o,c); jb=J.searchsorted(kn,'left')
        for q in sorted(prev,key=lambda q:q[2]):
            a=J.searchsorted(q[2],'right')-1
            if b-a<3: continue
            idx=np.arange(a,b+1); v=y[a]+(y[b]-y[a])*(idx-a)/(b-a)
            if (v-y[idx]).max()<=TOLW*A[jb-1] and (yb[idx]>=v-0.02*A[jb-1]).all():
                ta=q[2]; pa=q[3]; break
        else: continue
        k=np.searchsorted(ST,kn,'right')-1; tr=int(TR[k]) if k>=0 else 0
        nm='ptl' if tr==s else 'ctl'
        lines.append([int(kn),0,int(ta),float(pa),int(tb),float(pb),s,0,nm,a,b])
    for i,L in enumerate(lines):                                 # life: until the next line of the same direction, at most LIFE
        nx=[q[0] for q in lines[i+1:i+400] if q[6]==L[6] and q[0]>L[0] and (not SAMEA or q[2]==L[2])]
        end=min([L[0]+life]+nx[:1]); a,b=L[9],L[10]; s=L[6]
        j0=J.searchsorted(L[0],'left'); j1=J.searchsorted(end,'left')
        for j in range(j0,min(j1,len(J))):
            v=L[3]+(L[5]-L[3])*(j-a)/(b-a)
            if (max(o[j],c[j])<v) if s>0 else (min(o[j],c[j])>v): L[7]=int(J[j])+bar; end=min(end,L[7]+grace); break
        L[1]=int(end)
        res[L[8]].setdefault(tf,[]).append([L[0],L[1],L[2],round(L[3],5),L[4],round(L[5],5),L[6] if L[8]=='ptl' else -L[6],L[7]])
    print(tf,{k:len(v.get(tf,[])) for k,v in res.items()})
for nm in res: json.dump(res[nm],open(f'{OUT}_{nm}.json','w'),separators=(',',':'))
