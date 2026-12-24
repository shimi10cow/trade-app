"""Trend lines v3 (12/24 user: "the line with the most touches"). Causal, per TF, both sides (support under lows, resistance over highs).
At each newly confirmed swing (local extreme, K bars each side), every pair of recent swings is a candidate line (linear in bars). Score:
touches (wick within TT x ATR) minus penalty for wick pokes beyond by more than TT. A candidate is valid while no candle BODY has closed
beyond it by BT x ATR since its first point. The best valid line per (TF, side) is shown; a new best replaces it. When a body closes beyond
the shown line it is marked broken (dashed) and ends after GRACE. argv: TT PEN MINT out.json [periods]"""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
TT,PEN,MINT,OUT=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
BT=float(sys.argv[5]) if len(sys.argv)>5 else 0.05; NB=int(sys.argv[6]) if len(sys.argv)>6 else 0; KEEP=int(sys.argv[7]) if len(sys.argv)>7 else 1; K=2
PER=[('2003-06-01','2004-06-01'),('2009-09-01','2010-12-31'),('2017-09-01','2018-07-01')]
P={'M15':('15min',15,2*1440,3*60,12),'H1':('1h',60,7*1440,12*60,12),'H4':('4h',240,40*1440,2*1440,12),'D1':('1D',1440,200*1440,7*1440,10)}   # rule, bar, look, grace, swings kept
FLAT=0.3
m0=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); out={}
for tf,(rule,bar,look,grace,NS) in P.items():
    rows=[]
    for a0,b0 in PER:
        m=m0[pd.Timestamp(a0)-pd.Timedelta(days=look//1440+30):b0]
        X=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
        if tf=='D1': X=X[X.index.dayofweek<5]
        J=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); o,h,l,c=(X[k].values for k in 'ohlc')
        pc=np.roll(c,1); A=pd.Series(np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))).ewm(alpha=1/14).mean().values
        n=len(J); t_start=int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(a0)]))[0])
        for side in (1,-1):                                   # 1: support (lows), -1: resistance (highs)
            ext=l if side>0 else -h; bod=np.minimum(o,c) if side>0 else -np.maximum(o,c); E=ext; Bd=bod
            sw=[]; live=[]
            for j in range(2*K,n):
                now=int(J[j])+bar; i=j-K
                if E[i]==E[i-K:i+K+1].min(): sw.append(i)        # swing confirmed K bars later
                sw=[s for s in sw if J[s]>=J[j]-look][-NS:]
                def emit(cu,t1):
                    if cu['t0']>=t_start: rows.append([cu['t0'],int(t1),int(J[cu['ia']]),round(float(side*E[cu['ia']]),5),int(J[cu['ib']]),round(float(side*E[cu['ib']]),5),side,cu['br'] or 0])
                for cu in list(live):                             # lines on show: broken? (NB body closes beyond allowed before it counts)
                    ia,ib=cu['ia'],cu['ib']; v=E[ia]+(E[ib]-E[ia])*(j-ia)/(ib-ia)
                    if not cu['br'] and Bd[j]<v-BT*A[j]:
                        cu['nb']=cu.get('nb',0)+1
                        if cu['nb']>NB: cu['br']=now
                    if cu['br'] and now-cu['br']>=grace: emit(cu,now); live.remove(cu)
                if not sw or sw[-1]!=i: continue
                best=None
                for x in range(len(sw)):
                    for y in range(x+1,len(sw)):
                        ia,ib=sw[x],sw[y]
                        if ib-ia<3: continue
                        k=np.arange(ia,j+1); v=E[ia]+(E[ib]-E[ia])*(k-ia)/(ib-ia)
                        if (Bd[ia:j+1]<v-BT*A[ia:j+1]).sum()>NB: continue
                        if abs(E[ib]-E[ia])/(ib-ia)/A[ib]*10<FLAT: continue
                        d=(E[ia:j+1]-v)/A[ia:j+1]; tch=int((np.abs(d)<=TT).sum()); poke=int((d<-TT).sum())
                        if tch<MINT: continue
                        sc=tch-PEN*poke
                        if best is None or sc>best[0]: best=(sc,ia,ib)
                if best and not any((cu['ia'],cu['ib'])==best[1:] for cu in live):
                    live.append(dict(ia=best[1],ib=best[2],t0=now,br=0))
                    ok=[cu for cu in live if not cu['br']]
                    while len(ok)>KEEP: old=ok.pop(0); emit(old,now); live.remove(old)
            for cu in live: emit(cu,int(J[-1])+bar)
    rows.sort(); out[tf]=rows; print(tf,len(rows),flush=True)
json.dump(out,open(OUT,'w'),separators=(',',':'))
