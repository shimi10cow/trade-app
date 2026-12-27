from c3 import *
import warnings; warnings.simplefilter('ignore')
A=pickle.load(open('w25/lab.pkl','rb')); s=M1['NASDAQ100']; print(type(s),getattr(s,'columns',None),s.index[:2],s.index.tz,s.index[-1])
c=s['c'] if hasattr(s,'columns') and 'c' in s.columns else s
if hasattr(c,'columns'): c=c.iloc[:,-1]
if c.index.tz is None: c=c.tz_localize('UTC')
days=[d for d in C if d<=dt.date(2026,12,10)]
v=c.values; ix_=c.index.as_unit('ns').asi8
def at(ts): 
    i=np.searchsorted(ix_,ts.as_unit('ns').asi8,side='right')-1; o=np.where(i>=0,v[np.clip(i,0,None)],np.nan); return o
pv=[days[max(i-1,0)] for i in range(len(days))]; pv2=[days[max(i-2,0)] for i in range(len(days))]
def stamp(ds,tz,m): return (pd.DatetimeIndex([pd.Timestamp(d) for d in ds])+pd.Timedelta(minutes=m)).tz_localize(tz,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
T0={'H':{(d,x) for d,x in zip(A[(A.strategy=='H')&(A.pair=='NASDAQ100')].date,A[(A.strategy=='H')&(A.pair=='NASDAQ100')].dir)}}
g=A[A.strategy=='G5']; T0['G5']=set(zip(g.date,g.dir)); print({k:len(x) for k,x in T0.items()})
ex=JPH|USH|lastFri
def best(r,key):
    b=(0,)
    for th in np.arange(.8,3.2,.05):
        f={(d,'sell' if x>0 else 'buy') for d,x in zip(days,r) if abs(x)>=th and not(key=='G5' and d in ex)}
        h=len(f&T0[key]); F=2*h/(len(f)+len(T0[key])); b=max(b,(round(F,3),h,len(f),round(th,2)))
    return b
R=[]
# day bar ending on previous calendar trading day at NY hour m ; cc / oc variants
for tz,ms in(('America/New_York',range(9*60+30,18*60+1,15)),):
    for m in ms:
        e=at(stamp(pv,tz,m)); e2=at(stamp(pv2,tz,m)); cc=(e/e2-1)*100
        for k in T0: R.append((best(cc,k),k,'cc NY',m/60))
        for o in(0,9*60+30,-6*60):
            if o<m:
                r=(e/at(stamp(pv,tz,o))-1)*100
                for k in T0: R.append((best(r,k),k,f'open{o/60}',m/60))
for m in range(0,9*60,30):
    e=at(stamp(days,'Asia/Tokyo',m)); e2=at(stamp(pv,'Asia/Tokyo',m)); cc=(e/e2-1)*100
    for k in T0: R.append((best(cc,k),k,'cc JST',m/60))
for k in T0: print(k); [print('  ',x) for x in sorted([x for x in R if x[1]==k],reverse=True)[:10]]; print('  17:00cc',[x for x in R if x[1:]==(k,'cc NY',17.0)])
for d in(dt.date(2025,4,3),dt.date(2025,4,4),dt.date(2025,4,7),dt.date(2025,3,27),dt.date(2025,2,28)):
    i=days.index(d); print(S_(d),[(m,round(float((at(stamp([pv[i]],'America/New_York',int(m*60)))/at(stamp([pv2[i]],'America/New_York',int(m*60)))-1)[0]*100),2)) for m in(15,16,16.25,17)])
print('=== oc18'); 
for x in R:
    if x[2]=='open-6.0' and x[3] in(16,16.25,16.5,16.75,17): print(x)
def ser(o,m,cc=False): 
    e=at(stamp(pv,'America/New_York',m)); b=at(stamp(pv2,'America/New_York',m)) if cc else at(stamp(pv,'America/New_York',o)); return dict(zip(days,(e/b-1)*100))
q={'cc17':ser(0,1020,True),'oc17':ser(-360,1019),'cc1615':ser(0,975,True),'oc1615':ser(-360,975)}
print([(S_(d),{k:round(float(z[d]),2) for k,z in q.items()}) for d in days if dt.date(2025,4,1)<=d<=dt.date(2025,4,10)])
# days where cc17 and oc17 disagree on firing at their own best thresholds
for key in('H','G5'):
    act={d:s for d,s in T0[key]}
    for th in(1.8,2.1,2.4):
        f=lambda z,d:0 if abs(z[d])<th else (1 if z[d]>0 else -1)
        for a,b in(('cc17','oc17'),('cc17','cc1615')):
            dis=[d for d in days if f(q[a],d)!=f(q[b],d) and not(key=='G5' and d in ex)]
            t=lambda d:{'sell':1,'buy':-1}.get(act.get(d),0)
            print(key,th,a,sum(f(q[a],d)==t(d) for d in dis),b,sum(f(q[b],d)==t(d) for d in dis),'of',len(dis))
from chk0 import R as RR,mdl
y=A[(A.date==dt.date(2025,4,3))&(A.lot==.79)]
for n in('G5','G1','G3','B'): print(n,RR.get(n),mdl(y,*RR[n])[0],y.pips.values)
