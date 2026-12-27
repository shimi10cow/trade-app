import os
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.3')
src=open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0]
exec(src)
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime(s,'%Y-%m-%d %H:%M').timetuple())//60)
for ts,v in (('2010-03-31 02:45',1),('2010-03-31 10:45',1)):
    t=T(ts); a4=A4[HJ.searchsorted(t,'right')-1]
    for lv in [p for p,k in levels(v,t)][:3]:
        r=trig5(v,t,t+2*1440,lv,a4); print(ts,round(lv,5),r and (f(r[0]),r[1]))
v=1; t=T('2010-03-31 10:45'); a4=A4[HJ.searchsorted(t,'right')-1]; tmax=t+2*1440
has=[r for r in CT['M15'] if (r[5]-r[3])*v<0 and r[2]>=t-2*1440 and r[0]<=tmax]
print('M15 調整TL',[(f(r[0]),f(r[2]),f(r[4]),f(r[7]) if r[7] else '-') for r in has])
i=MJ.searchsorted(T('2010-03-31 17:15'),'right')-1; print('bar',f(int(MJ[i])))
hi,lo=(Ml,Mh); sg=-1; i0=MJ.searchsorted(t,'right'); s0=i0-4; zz=0.3*a4
for i in (i,):
    seg=sg*hi[s0:i]; j=s0+int(seg.argmax()); print('bottom',f(int(MJ[j])),hi[j])
    mn=None; m=None; k=j
    while k>=max(0,j-48):
        x=lo[k]
        if mn is None or sg*(x-mn)<0: mn,m=x,k
        elif sg*(hi[k]-mn)>zz: break
        k-=1
    print('L',mn,f(int(MJ[m])),'stop at',f(int(MJ[k])), 'cond rise',sg*(hi[j]-mn),PROM*a4,'closed', (sg*(Mc[m+1:i]-mn)<0).any(), 'now', sg*(Mc[i]-mn))
