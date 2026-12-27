# long-run test of the newly found rules + refined triggers (5m data 2012-)
from bt5 import *
u=D['USDJPY']; r5=(u.pct_change(5)*100).shift(1)
f3={d for d in C if d.weekday()==4 and any((d+dt.timedelta(k)).day in(5,10,15,20,25,30) for k in(3,4))}
for a,b,z in((600,1005,NYT),(660,1005,NYT),(540,900,JS)):
    run(f'A3 5日安 {a}-{b}','USDJPY',1,{d for d in f3 if r5.get(d,0)<0},z,a,b,2.5); run('  同 5日高','USDJPY',1,{d for d in f3 if r5.get(d,0)>=0},z,a,b,2.5)
de={d for d in C if d.month==12 and d.day>=15}
for p in('EURUSD','GBPUSD'): run('F 12/15-31 '+p,p,-1,de,LD,900,960,c[p])
z=sum(D[p].pct_change(3)/D[p].pct_change().rolling(20).std() for p in('EURUSD','EURGBP','EURJPY','EURAUD'))/4; z=z.shift(1)
run('K2 ユーロ全面高z>=1.75','EURJPY',-1,{d for d in C if z.get(d,0)>=1.75},NYT,60,420,3.1)
