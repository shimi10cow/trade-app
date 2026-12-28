import json,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0,SP); from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); m15=m.resample('15min').agg({'h':'max','l':'min','c':'last'}).dropna()
J=np.asarray(server_to_jst_min(pd.DatetimeIndex(m15.index))+15); H,Lw,C=m15.h.values,m15.l.values,m15.c.values
LOG={}
for y in (2010,2013,2017,2023):
    for e in json.load(open(f'{SP}/trign_m/wide_{y}_diag.json'))['log']: LOG.setdefault((e['v'],e['t0']),[]).append(e)
ts=lambda j: pd.Timestamp(int(J[j]-15)*60_000_000_000).strftime('%m-%d %H:%M')
cases=[('2010-04-09 23:00',1),('2010-09-13 10:00',1),('2013-09-17 04:00',1),('2013-10-29 19:15',-1),('2017-04-11 16:30',1),('2023-07-12 20:45',1)]+([(s,v) for s,v in json.loads(sys.argv[1])] if len(sys.argv)>1 else [])
for s,v in cases:
    t=int(pd.Timestamp(s).value//60_000_000_000)+15
    k=sorted([kk for kk in LOG if kk[0]==v and abs(kk[1]-t)<=60],key=lambda kk:abs(kk[1]-t))
    if not k: print(s,'no log'); continue
    for e in LOG[k[0]]:
        lv,a4,t0=e['lv'],e['a4'],e['t0']; X=Lw if v>0 else H
        a=J.searchsorted(t0-24*60); i0=J.searchsorted(t0); i1=J.searchsorted(t0+24*60)
        pre=X[a:i0]; li=a+(pre.argmin() if v>0 else pre.argmax()); post=X[i0:i1]; pi=i0+(post.argmin() if v>0 else post.argmax())
        print(s,v,e['line'],e['trig'],f"lv {lv:.5f}",'| 24 時間前から触れるまでの一番：線から',round(v*(X[li]-lv)/a4,2),'ATR4',ts(li),'| 触れた後 24 時間の一番：',round(v*(X[pi]-lv)/a4,2),ts(pi))
