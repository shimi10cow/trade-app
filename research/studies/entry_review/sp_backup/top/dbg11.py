import os
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1')
src=open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0]
exec(src)
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime(s,'%Y-%m-%d %H:%M').timetuple())//60)
for ts,te,v in (('2010-04-13 15:45','2010-04-13 16:00',1),('2018-04-10 10:30','2018-04-10 16:30',1),('2018-03-30 00:30','2018-03-30 16:45',1)):
    t=T(ts); a4=A4[HJ.searchsorted(t,'right')-1]; lv=[p for p,k in levels(v,t)]
    print(ts,'levels',[(round(p,5),k) for p,k in levels(v,t)][:4],'view',uview(t))
    for l in lv[:2]:
        r=trig5(v,t,t+2*1440,l,a4); print('   trig5',round(l,5),r and (f(r[0]),r[1]))
    i=MJ.searchsorted(T(te),'right')-1; P=zigzag(max(0,MJ.searchsorted(t-24*60)),i,0.5*a4)
    print('   zigzag',' '.join(('高' if k>0 else '安')+f(int(MJ[j]))[6:]+f"({p:.5f})" for k,j,p in P[-6:]),'| 入る足の終値',Mc[i])
