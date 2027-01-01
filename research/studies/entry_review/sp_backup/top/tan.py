import sys; sys.path.insert(0,'.')
import pbline as PL, pandas as pd, numpy as np
mn=lambda s: pd.Timestamp(s).value//60_000_000_000; d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/t2.py').read(); W=eval(src[src.index('W=[')+2:src.index('\n',src.index('W=['))])
t3=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/t3.py').read(); AJ=eval(t3[t3.index('AJ=[')+3:t3.index('\n',t3.index('AJ=['))])
NEW=[('2005-03-03 00:30',1,'03-01 21:00','03-02 17:00'),('2005-05-05 16:15',1,'05-04 13:00','05-04 23:00')]
E12=[('2012-04-24 04:45',1,'04-21 05:00','04-23 14:00'),('2012-04-24 22:30',1,'04-21 05:00','04-23 14:00')]
L=[('EURUSD','2005-02-01','2005-06-01',W+NEW,'2005'),('AUDJPY','2023-10-01','2024-01-01',AJ,'2023'),('EURUSD','2012-03-01','2012-06-01',E12,'2012')]
ok=n=0
for S,a,b,LL,Y in L:
    T,o,h,l,c,A,PV=PL.load(S,a,b)
    for te,v,x,yv in LL:
        if not x: continue
        s=1 if v<0 else -1; y=l if s>0 else -h
        i1=T.searchsorted(mn(f'{Y}-{x}')) if not x.startswith('12') or Y!='2023' else T.searchsorted(mn(f'{Y}-{x}'))
        i2=T.searchsorted(mn(f'{Y}-{yv}')); ie=T.searchsorted(mn(te))
        lo=i1+1+int(np.argmin((-y if True else y)[i1+1:ie]*1)) if False else None
        # the pullback's far end: sell → highest high (y=-h lowest) between i1 and te
        far=i1+1+int(np.argmin(-(h if s>0 else -l)[i1+1:ie])) if s>0 else i1+1+int(np.argmax(l[i1+1:ie]*-1*-1))
        hy=(h if s>0 else -l)   # sell pullback up: far end is the highest high
        far=i1+1+int(np.argmax(hy[i1+1:ie]))
        js=range(i1+2,far+1)
        if not len(js): print(S,te,'範囲なし'); continue
        sl=[(y[j]-y[i1])/(j-i1) for j in js]; jt=js[int(np.argmin(sl))]   # sell: rising line under lows: smallest slope that no low goes under
        g=d(T[jt]); n+=1; ok+= g==yv
        print(S[:2],te[:16],'欲しい2点目',yv,'接線',g,'○' if g==yv else '')
print(ok,'/',n)
