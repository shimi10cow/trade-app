from an2 import *
import datetime as dt
from sklearn.tree import DecisionTreeClassifier,export_text
from sklearn.model_selection import cross_val_predict,StratifiedKFold
from sklearn.metrics import roc_auc_score
C=[t for t in cal if dt.date(2026,1,2)<=t<=dt.date(2026,12,24)]
def D(p,s,a,b): return {t for t in d[(d.pair==p)&(d.dir==s)&(d.r>=a)&(d.r<b)].date}
def cmp(n,A,R):
    R=set(R)&set(C); print(f'[{n}] actual {len(A)} rule {len(R)} hit {len(A&R)} | traded-not-rule',[str(t)[5:]+t.strftime('%a') for t in sorted(A-R)],'| rule-not-traded',[str(t)[5:]+t.strftime('%a') for t in sorted(R-A)])
got=set()
for m in range(1,13):
    for q in (5,10,15,20,25,30):
        try:t=dt.date(2026,m,q)
        except: continue
        while t.weekday()>4: t-=dt.timedelta(1)
        got.add(t)
cmp('gotobi USDJPY buy .31',D('USD/JPY','buy',.29,.34),got)
g2={t for t in got if t.day>=18 and t.day<=25}
cmp('gotobi 20/25 USDJPY sell .31',D('USD/JPY','sell',.29,.34),g2)
fri={t for t in C if t.weekday()==4}; F=D('EUR/USD','sell',.08,.12); F2=D('GBP/USD','sell',.08,.108)
cmp('Fri EURUSD .10',F,{t for t in fri if t.day>7}); cmp('Fri GBP .10',F2&fri,{t for t in fri if t.day>7})
lbd=[max(t for t in C+[dt.date(2026,12,31)] if t.month==m) for m in range(1,13)]
me=D('USD/CHF','sell',.08,.12)|D('USD/CHF','buy',.09,.12); cmp('month-end basket',{t for t in F2|D('GBP/USD','buy',.08,.108)}-F,lbd)
pen=[sorted(t for t in cal if t.month==m and t.year==2026)[-2] for m in range(1,13)]; cmp('USDCHF .31 sell',D('USD/CHF','sell',.29,.34),pen)
print('--month-end direction')
nas=S['NASDAQ100'].c; 
for t in lbd[:11]:
    pm=[x for x in cal if x<dt.date(2026,t.month,1)][-1]; prev=cal[cal.index(t)-1]
    r={p:round((S[p].c.get(prev,np.nan)/S[p].c.get(pm,np.nan)-1)*100,1) for p in('GBP/USD','EUR/USD','AUD/USD','USD/CHF','USD/JPY','NASDAQ100')}
    y=d[(d.date==t)&(d.pair=='USD/CHF')]; print(t,'USDCHF',list(zip(y.dir,y.lot,y.pl)),r)
print('--NASDAQ'); f=FT['NASDAQ100']; A=D('NASDAQ100','buy',.1,.3)|D('NASDAQ100','sell',.1,.3)
pc=nas.pct_change().shift(1)*100; o=pc.reindex(C).dropna(); o=o.reindex(o.abs().sort_values(ascending=False).index)
print([(str(t)[5:],round(v,1),'T' if t in A else '-') for t,v in o.head(32).items()]); print('traded not in list',[ (str(t),round(pc.get(t,np.nan),2)) for t in A-set(o.head(32).index)])
def tree(n,p,A,extra=(),depth=3,leaf=6):
    f=FT[p].reindex(C).drop(columns=['c','atr','today']).copy()
    for q in extra: 
        g=FT[q].reindex(C)[['r1','r5','ma20','pos20','r20']]; g.columns=[q[:7]+c for c in g.columns]; f=f.join(g)
    f['dow']=[t.weekday() for t in f.index]; f['dom']=[t.day for t in f.index]
    f=f.dropna(); y=np.array([t in A for t in f.index]).astype(int)
    m=DecisionTreeClassifier(max_depth=depth,min_samples_leaf=leaf,class_weight='balanced',random_state=0)
    P=cross_val_predict(m,f,y,cv=StratifiedKFold(5,shuffle=True,random_state=0),method='predict_proba')[:,1]
    m.fit(f,y); print('##',n,'n',y.sum(),'/',len(y),'CV AUC %.2f'%roc_auc_score(y,P)); print(export_text(m,feature_names=list(f.columns),show_weights=True))
f0=['brkH','brkL','gap']
for p in FT: FT[p]=FT[p].drop(columns=f0)
tree('GBPUSD .23 sell','GBP/USD',D('GBP/USD','sell',.22,.26),['EUR/USD','AUD/USD'])
tree('GBPUSD .12 sell','GBP/USD',D('GBP/USD','sell',.108,.13))
tree('EURJPY .14 buy','EUR/JPY',D('EUR/JPY','buy',.12,.16))
tree('EURJPY .14 sell','EUR/JPY',D('EUR/JPY','sell',.12,.16),leaf=3)
tree('USDJPY .63 buy','USD/JPY',D('USD/JPY','buy',.58,.7)); tree('USDJPY .63 sell','USD/JPY',D('USD/JPY','sell',.58,.7))
