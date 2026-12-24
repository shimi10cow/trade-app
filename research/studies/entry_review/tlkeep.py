"""How long to keep a broken line on show. A broken line ends at the first of: a newer line of the same TF and kind (NEXT), price FAR x ATR
beyond it (FAR), MAXD days after the break. argv: NEXT(0/1) FAR MAXD out_prefix"""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0-home'.replace('-home','')+'/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
NEXT,FAR,MAXD,OUT=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
IN=sys.argv[5] if len(sys.argv)>5 else f'{SP}/review/data/{{}}_EURUSD.json'
UNB=float(sys.argv[6]) if len(sys.argv)>6 else 0   # 12/24: unbroken lines also stay until the next line (at most UNB days)
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); FR={}
for tf,rule in (('M15','15min'),('H1','1h'),('H4','4h'),('D1','1D')):
    Y=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': Y=Y[Y.index.dayofweek<5]
    JJ=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
    FR[tf]=(JJ,Y.c.values,A)
for nm in ('ptl','ctl'):
    D=json.load(open(IN.format(nm)))
    for tf,R in D.items():
        R.sort(); JJ,C,A=FR[tf]; bar={'M15':15,'H1':60,'H4':240,'D1':1440}[tf]
        for k,r in enumerate(R):
            if not r[7]:
                if UNB:
                    nx=[q[0] for q in R[k+1:k+60] if q[6]==r[6] and q[0]>r[0]]; r[1]=max(r[1],min([r[1]+UNB*1440]+nx))
                continue
            end=r[7]+MAXD*1440
            if NEXT:
                nx=[q[0] for q in R[k+1:k+60] if q[6]==r[6] and q[0]>r[0]]
                if nx: end=min(end,nx[0])
            if FAR<90:
                ia,ib=JJ.searchsorted(r[2]),JJ.searchsorted(r[4]); i0=JJ.searchsorted(r[7]); i1=JJ.searchsorted(end)
                sup=r[3]<r[5] if nm=='ptl' else r[3]>r[5]          # which side price should be: ptl up = support; ctl up-trend = resistance
                s=1 if ((nm=='ptl')==(r[6]>0)) else -1             # +1: line under price before the break
                for i in range(i0,min(i1,len(JJ))):
                    v=r[3]+(r[5]-r[3])*(i-ia)/max(1,ib-ia)
                    if s*(v-C[i])>FAR*A[i]: end=min(end,int(JJ[i])+bar); break
            r[1]=max(r[1],int(end))
    json.dump(D,open(f'{OUT}_{nm}.json','w'))
