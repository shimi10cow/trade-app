"""Wide lines for every TF: when a newer (steeper) propulsion section of the same side breaks, the section it replaced comes back
(until a close beyond it, or FAR from price / 3x its original life). Output rows in the ptl format."""
import json,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json')); out={}
for tf,rule,mins,maxlife in (('D1','1D',1440,200*1440),('H4','4h',240,40*1440),('H1','1h',60,10*1440)):
    X=m.resample(rule).agg(agg).dropna(); J=server_to_jst_min(pd.DatetimeIndex(X.index))+mins; C=X.c.values
    rows=[]; L=PT[tf]
    for k,r in enumerate(L):
        if r[7]: continue
        nxt=[q for q in L[k+1:k+8] if q[6]==r[6] and q[0]>=r[1]-1 and q[7]]
        if not nxt: continue
        tb=min(q[7] for q in nxt); s=r[6]; sl=(r[5]-r[3])/(r[4]-r[2])
        i0=np.searchsorted(J,tb); end=None
        for i in range(i0,min(len(J),np.searchsorted(J,tb+maxlife))):
            if s*(C[i]-(r[3]+sl*(J[i]-r[2])))<0: end=int(J[i]); break
        rows.append([int(tb),int(end or J[min(len(J)-1,np.searchsorted(J,tb+maxlife))]),r[2],r[3],r[4],r[5],s,end])
    out[tf]=rows; print(tf,len(rows))
json.dump(out,open(f'{SP}/review/data/ptlw_EURUSD.json','w'))
