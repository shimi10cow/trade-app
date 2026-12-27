exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime('2018-'+s,'%Y-%m-%d %H:%M').timetuple())//60)
# #4: level 1.23586, touch 03-22 11:30, entry 17:30
p=1.23586
for tf,J,C_ in (('H1',H1J,H1c),('H4',HJ,Hc)):
    i0,i1=J.searchsorted(T('03-22 08:00')),J.searchsorted(T('03-22 18:00'))
    print('#4',tf,[(f(int(J[i])),round(float(C_[i]),5)) for i in range(i0,i1)])
# #6: M15 pivots before entry 04-10 09:30
P=[r for r in PM[:PMK.searchsorted(T('04-10 09:30'),'right')] if r[2]>=T('04-09 20:00')]
print('#6 M15 山谷',[('高' if r[1]>0 else '安',f(r[2]),r[3]) for r in P])
i0,i1=MJ.searchsorted(T('04-10 08:00')),MJ.searchsorted(T('04-10 10:00'))
print('#6 M5 終値',[(f(int(MJ[i])),round(float(Mc[i]),5)) for i in range(i0,i1)])
