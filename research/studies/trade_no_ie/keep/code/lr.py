from bt6 import *
hw={k:[d for d in v if d not in US] for k,v in mon.items() if len(v)>5}
a2=set()
for k,v in hw.items():
    for d in v[-3:]:
        if d.weekday()==2: a2.add(d)
run('A2 水曜&月末3営業日内','USDJPY',1,a2,LD,540,1260,2.1); run('  除外側(最終水曜T-4以前)','USDJPY',1,lw-a2,LD,540,1260,2.1)
nas_=D['NAS100USD']; g=(nas_.pct_change()*100).shift(1)
for p in('EURUSD','GBPUSD','AUDUSD'): run('F③ z<=-1.5&前日安 '+p,p,-1,{d for d in C if z20.get(d,0)<=-1.5 and g.get(d,0)<=0}-T(-3),LD,900,960,c[p])
