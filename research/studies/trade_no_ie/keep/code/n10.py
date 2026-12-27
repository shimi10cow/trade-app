# long-run test of the newly found rules + refined triggers (5m data 2012-)
from bt5 import *
u=D['USDJPY']; r5=(u.pct_change(5)*100).shift(1)
f3={d for d in C if d.weekday()==4 and any((d+dt.timedelta(k)).day in(5,10,15,20,25,30) for k in(3,4))}
GX=set()
for y in Y[:-1]:
    for m in range(1,13):
        for q in(10,15,20,25):
            t=dt.date(y,m,q)
            while t.weekday()>4 or t in JP: t-=dt.timedelta(1)
            GX.add(t)
run('A3 5日安','USDJPY',1,{d for d in f3-GX if r5.get(d,0)<0},JS,570,595,2.1); run('  同 5日高','USDJPY',1,{d for d in f3-GX if r5.get(d,0)>=0},JS,570,595,2.1)
