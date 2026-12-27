import os,sys
os.environ.update(BR='1',TRIG='6',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3')
exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime(s,'%Y-%m-%d %H:%M').timetuple())//60)
for ts,v,lab in (('2010-03-31 17:15',1,'良'),('2010-04-08 16:30',-1,'良'),('2010-04-14 09:45',1,'良'),('2010-05-04 19:00',-1,'悪'),('2010-05-05 10:00',-1,'悪'),('2010-05-05 20:45',-1,'悪')):
    t=T(ts); P=[r for r in PM[:PMK.searchsorted(t,'right')] if r[2]>=t-30*60]
    print(lab,ts,'買' if v>0 else '売',' '.join(('高' if r[1]>0 else '安')+f(r[2])[6:]+f"({r[3]:.5f})" for r in P))
