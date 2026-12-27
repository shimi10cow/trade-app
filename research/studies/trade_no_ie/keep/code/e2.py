from two import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); d_=lambda *a:dt.date(*a)
c=DY['NASDAQ100'].c; nz=((c-c.rolling(20).mean())/c.rolling(20).std()).shift(1)
FE=A[(A.strategy=='F')&(A.pair=='EUR/USD')]; X=set(FE.date); G=A[(A.strategy=='F')&(A.pair=='GBP/USD')]; T3=T(-3)
exc={d for d in C if d in T3 or nz.get(d,0)<=-1.3 or (d.month==12 and d.day>=15) or d in G[G.date.notna()].date.values}
only={d for d in X if d not in exc}; print('EUR only',[S_(d) for d in sorted(only)])
M=set(A[(A.strategy=='M')&(A.pair=='EUR/USD')].date)
fomc={d_(2025,*x) for x in((1,29),(3,19),(5,7),(6,18),(7,30),(9,17),(10,29),(12,10))}|{d_(2026,*x) for x in((1,28),(3,18),(4,29),(6,17),(7,29),(9,16),(10,28),(12,9))}
nx=lambda S:{W[ix[d]+1] for d in S}; mins={W[ix[d]+15] for d in fomc if d<d_(2026,11,15)}
for n,s in(('FOMC翌日',nx(fomc)),('議事録翌日(3週後)',nx(mins)),('木曜',{d for d in C if d.weekday()==3})):
    s={d for d in s if d in C and d<=L_ and not GAP(d)}; print(n,'日数',len(s),'EUR単独',len(s&only),'F EUR全体',len(s&X),'M',len(s&M))
e=DY['EUR/USD']; at=pd.concat([e.h-e.l,(e.h-e.c.shift()).abs(),(e.l-e.c.shift()).abs()],axis=1).max(axis=1).rolling(14).mean()
F={'1日':(e.c.diff()/at).shift(1),'3日':(e.c.diff(3)/at).shift(1),'5日':(e.c.diff(5)/at).shift(1),'20日':(e.c.diff(20)/at).shift(1),'z20':((e.c-e.c.rolling(20).mean())/e.c.rolling(20).std()).shift(1),'終値位置':((e.c-e.l)/(e.h-e.l)).shift(1)}

r=F['1日']; el=[d for d in C if not GAP(d) and d<=L_ and d not in exc]; al=[d for d in C if not GAP(d) and d<=L_]
for th in(-.9,-.95,-1.0,-1.1):
    for n,w in(('木',(3,)),('木金',(3,4)),('月火水',(0,1,2)),('全',range(5))):
        s={d for d in el if r.get(d,0)<=th and d.weekday() in w}; print(th,n,'発火',len(s),'EUR単独',len(s&only),'未取引',[S_(d) for d in sorted(s-only)][:8])
print('FOMC/議事録翌日: 前日ユーロ下落の有無')
for n,q in(('FOMC',nx(fomc)),('議事録',nx(mins))):
    for d in sorted(q):
        if d in al: print(n,S_(d),round(float(r.get(d,0)),2),'売りあり' if d in X else '-', '(他条件の日)' if d in exc else '', 'M' if d in M else '')
print('木金で1ATR下落かつ他条件の日(元々Fが動く日)'); print([(S_(d),d in X) for d in al if d in exc and r.get(d,0)<=-1 and d.weekday() in(3,4)])
print('M', [(th,len({d for d in al if r.get(d,0)<=th}),len({d for d in M if r.get(d,0)<=th}),len(M)) for th in(-.8,-1,-1.2,-1.5)])
