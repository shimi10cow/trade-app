import os
os.environ.update(BR='1',TRIG='6',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1')
exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime('2018-'+s,'%Y-%m-%d %H:%M').timetuple())//60)
for ts,v in (('02-07 04:30',-1),('03-08 21:30',1)):
    t=T(ts); k=T4.searchsorted(t,'right')-1
    print(ts,'H4 st',[(f(S4[i][0]),S4[i][1]) for i in range(k-3,k+1)],'door',door(v,t),'hz',hz_new(v,t))
    print('  H4 山谷',[('高' if r[1]>0 else '安',f(r[2]),r[3]) for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-14*1440])
t=T('03-08 21:30'); v=1; k=T4.searchsorted(t,'right')-1
while k>0 and S4[k-1][1]==v: k-=1
tt=S4[k][0]; H=[r for r in P4[:PK['H4'].searchsorted(tt,'right')] if r[1]==v and r[2]<tt]; p=H[-1][3]
j0=HJ.searchsorted(tt); j=HJ.searchsorted(t,'right')-1; a=A4[j]
print('turn',f(tt),'p',p,'min close-p /a',round(float((Hc[j0:j+1]-p).min()/a),2))
near=v*((Hl)[j0:j+1]-p)<=0.3*a; print('rets',int(((near[1:])&(~near[:-1])).sum()))
