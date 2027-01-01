import sys,json; sys.path.insert(0,'.')
import pbline as PL, pandas as pd, numpy as np
SPD='/tmp/claude-0/s/784052288241/scratchpad'
mn=lambda s: pd.Timestamp(s).value//60_000_000_000; d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
U=[('AUDJPY','2023-10-01','2023-11-10',1,'2023-10-25 21:00','2023-10-26 05:00'),('EURUSD','2005-02-20','2005-03-10',1,'2005-03-01 21:00','2005-03-02 17:00'),('EURUSD','2005-04-25','2005-05-10',1,'2005-05-04 13:00','2005-05-04 23:00'),('EURUSD','2012-04-10','2012-05-01',1,'2012-04-21 05:00','2012-04-23 14:00'),('EURUSD','2012-04-10','2012-05-01',1,'2012-04-27 05:00','2012-04-27 13:00')]
for S,a,b,v,t1,t2 in U:
    D=PL.load(S,a,b); T,o,h,l,c,A,PV=D; M=json.load(open(f'{SPD}/review/data/dow_{S}_M15.json'))['piv']
    k=1 if v>0 else -1   # buy: pullback down, line on highs
    for t in (t1,t2):
        x=mn(t); i=T.searchsorted(x); y=h if k>0 else -l
        fr=[n for n in (1,2,3,4,6) if i-n>=0 and i+n<len(T) and y[i]>=y[i-n:i+n+1].max()]
        h1=[p for p in PV if p[1]==k and abs(p[2]-x)<=60]; m15=[p for p in M if p[1]==k and x-15<=p[2]<x+60]
        print(S,t,'H1ダウ' if h1 else '-', 'M15ダウ'+d(m15[0][2]) if m15 else '-', '左右何本で一番高い',max(fr) if fr else 0)
