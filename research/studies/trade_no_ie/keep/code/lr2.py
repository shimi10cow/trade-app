from bt6 import *
import inspect
n=D['NAS100USD']; print(type(n),getattr(n,'columns',None)); g=(n.pct_change()*100).shift(1); a=(n.diff()/n.diff().abs().rolling(14).mean()/1.0).shift(1)
# ATR proxy from closes: scale so 0.95*ATR(h-l) ~ use mean abs change *1.35
k=1.35
b={d for d in C if g.get(d,0)<=-1.9 and a.get(d,0)<=-.95*k and d.weekday()!=3}; s={d for d in C if g.get(d,0)>=2.0 and a.get(d,0)>=.95*k}
b0={d for d in C if g.get(d,0)<=-2.1}
for nm,p in(('USDJPY','USDJPY'),('NAS','NAS100USD')):
    for q,dd,sg in(('買 新条件',b,1),('買 旧条件',b0,1),('売 新条件',s,-1)):
        try: run(f'H {nm} {q}',p,sg,dd,JS,480,1740,c.get(p,2.1))
        except Exception as e: print(nm,q,repr(e))
