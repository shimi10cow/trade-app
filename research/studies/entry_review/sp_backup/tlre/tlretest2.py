"""12/24 user: a broken line stays only while it is still in play: if price comes back to it (within TT x ATR, from the broken side) within
# 1/1 YR=2023-10:2024-01 env: only this window (quick checks; unset = all, as before)
WIN days, it stays until GR after that return (again and again); otherwise it ends as before. argv: in_prefix out_prefix TT WIN"""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
SYM=__import__('os').environ.get('SYM','EURUSD')   # 12/30 通貨（初期 EURUSD）
from rvlib import server_to_jst_min
IN,OUT,TT,WIN=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
GR={'M15':180,'H1':720,'H4':2*1440,'D1':7*1440}; m=pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); _YR=__import__('os').environ.get('YR'); m=m[_YR.split(':')[0]:_YR.split(':')[1]] if _YR else m; FR={}
for tf,rule in (('M15','15min'),('H1','1h'),('H4','4h'),('D1','1D')):
    Y=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1' and not __import__('os').environ.get('WKND'): Y=Y[Y.index.dayofweek<5]   # 12/31 WKND=1 keeps weekend days
    JJ=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
    FR[tf]=(JJ,Y.h.values,Y.l.values,A)
MAXR={'M15':1440,'H1':3*1440,'H4':10*1440,'D1':40*1440}   # 12/25 #1: a broken line is not kept for months (H1 at most 3 days after its break)
nret=0
for nm in ('ptl','ctl'):
    D=json.load(open(IN.format(nm)))
    for tf,R in D.items():
        JJ,H,L,A=FR[tf]; bar={'M15':15,'H1':60,'H4':240,'D1':1440}[tf]
        for r in R:
            if not r[7]: continue
            s=1 if ((nm=='ptl')==(r[6]>0)) else -1          # +1: the line was under price (support) before the break
            ia,ib=JJ.searchsorted(r[2]),JJ.searchsorted(r[4]); i=JJ.searchsorted(r[7]); last=r[7]
            while True:
                i1=JJ.searchsorted(last+WIN*1440); hit=None
                for k in range(i+1,min(i1,len(JJ))):
                    v=r[3]+(r[5]-r[3])*(k-ia)/max(1,ib-ia)
                    if (H[k]>=v-TT*A[k]) if s>0 else (L[k]<=v+TT*A[k]): hit=k; break
                if hit is None: break
                last=int(JJ[hit])+bar; i=hit+int(GR[tf]/bar); nret+=1
                if last-r[7]>MAXR[tf]: break
            r[1]=max(r[1],last+GR[tf]) if last>r[7] else r[1]
    json.dump(D,open(OUT.format(nm),'w'))
print('戻ってきた回数',nret)
