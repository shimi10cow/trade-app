import os,sys
os.environ.update(BR='1',TRIG='6',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3')
exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime(s,'%Y-%m-%d %H:%M').timetuple())//60)
_t=trig4
def trig4(v,t0,tmax,lv,a4):
    r=_t(v,t0,tmax,lv,a4); return r
for e in ent:
    for ts in os.environ["TS"].split(","):
        if abs(e['te']-T(ts))<=15:
            v,t0,te=e['v'],e['t0'],e['te']; a4=e['a4']
            P=[r for r in PM[:PMK.searchsorted(te-15,'right')] if r[2]>=t0-12*60]; hs=[r for r in P if r[1]==v]
            print(ts,'触れた',f(t0),'ATR4',round(a4,5),'壊した点',f(hs[-1][2]),hs[-1][3],'| 山谷',' '.join(('高' if r[1]>0 else '安')+f(r[2])[6:]+f"({r[3]:.5f})" for r in P))
            i0,i1=MJ.searchsorted(t0-60),MJ.searchsorted(te,'right')
            print('   M15',' '.join(f"{f(int(MJ[i]))[6:]}:{Mh[i]:.4f}/{Ml[i]:.4f}/{Mc[i]:.4f}" for i in range(i0,i1)))
