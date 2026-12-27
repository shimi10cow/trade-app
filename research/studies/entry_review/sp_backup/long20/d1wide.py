"""The user's D1 line: when the newest (steep) D1 propulsion section breaks, fall back to the previous, flatter section
('もうちょい広いところで引き直す'). Find when such a wide line is broken by a D1 close."""
import json,sys,numpy as np,pandas as pd,datetime
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d')
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); D=m.resample('1D').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
D['J']=server_to_jst_min(pd.DatetimeIndex(D.index)); D=D.reset_index(drop=True); J=D.J.values+1440; C=D.c.values
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))['D1']
ev=[]
for k,r in enumerate(PT):
    if r[7]: continue                                  # this line itself broke: nothing wider to fall back to here
    # replaced by a newer section of the same side; was that newer one (or its successors) broken later?
    nxt=[q for q in PT[k+1:k+6] if q[6]==r[6] and q[0]>=r[1]-1]
    if not nxt or not any(q[7] for q in nxt): continue
    tb=min(q[7] for q in nxt if q[7])
    s=r[6]; sl=(r[5]-r[3])/(r[4]-r[2])
    i0=np.searchsorted(J,tb)
    for i in range(i0,min(len(J),i0+200)):
        v=r[3]+sl*(J[i]-r[2])
        if s*(C[i]-v)<0: ev.append(dict(side=s,steep_broken=int(tb),wide_broken=int(J[i]),a=int(r[2]),b=int(r[4]))); break
json.dump(ev,open(f'{SP}/long20/d1wide.json','w'))
print(len(ev)); [print('買い側' if e['side']>0 else '売り側','急な線が割れた',f(e['steep_broken']),'→ 広い線が割れた',f(e['wide_broken']),'（線',f(e['a']),'〜',f(e['b']),'）') for e in ev if 2017<=int(f(e['wide_broken'])[:2])+2000<=2019]
