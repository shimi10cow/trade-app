import re
src=open('an4.py').read()
pre=src[:src.index("got=set()")]; exec(pre)
JP={dt.date(2026,*q) for q in [(1,1),(1,2),(1,12),(2,11),(2,23),(3,20),(4,29),(5,4),(5,5),(5,6),(7,20),(8,11),(9,21),(9,22),(9,23),(10,12),(11,3),(11,23)]}
def back(t):
    while t.weekday()>4 or t in JP or t not in cal: t-=dt.timedelta(1)
    return t
mon=range(1,13)
G4={back(dt.date(2026,m,q)) for m in mon for q in(10,15,20,25)}; G2={back(dt.date(2026,m,q)) for m in mon for q in(20,25)}
bd={m:sorted(t for t in cal if t.year==2026 and t.month==m) for m in mon}
last={bd[m][-1] for m in mon}
A=D('USD/JPY','buy',.29,.34); 
lastwed={max(t for t in bd[m] if t.weekday()==2) for m in mon}
cmp('gotobi 10/15/20/25 JP cal BUY',A,G4); cmp(' + last Wed',A,G4|lastwed)
B=D('USD/JPY','sell',.29,.34)|{dt.date(2026,6,25)}
cmp('SELL 20/25+monthend',B,G2|last)
lf={max(t for t in bd[m] if t.weekday()==4) for m in mon}
cmp('Fri EUR+GBP',D('EUR/USD','sell',.08,.12),{t for t in C if t.weekday()==4 and t.day>7}-lf)
cmp('CHF T-2',D('USD/CHF','sell',.29,.34),{t for t in (bd[m][-2] for m in mon) if t.weekday()!=4})
Bb=D('USD/JPY','buy',.58,.7); Bs=D('USD/JPY','sell',.58,.7)
cmp('USDJPY .63 buy T-3',Bb,{bd[m][-3] for m in mon})
for nm,Z in(('buy',Bb),('sell',Bs)):
    print(nm,'by bizday-from-end',sorted(__import__('collections').Counter(bd[t.month].index(t)-len(bd[t.month]) for t in Z).items()),'dom',sorted(__import__('collections').Counter(t.day for t in Z).items()))
    print([str(t)[5:]+t.strftime('%a') for t in sorted(Z)])
fomc={dt.date(2026,*q) for q in[(1,28),(3,18),(4,29),(6,17),(7,29),(9,16),(10,28),(12,9)]}
T={'GBP.23':D('GBP/USD','sell',.22,.26),'EUR.27':D('EUR/USD','sell',.25,.3),'AUD.22':D('AUD/USD','sell',.208,.25)|{dt.date(2026,3,16),dt.date(2026,7,24)},'GBP.05s':D('GBP/USD','sell',.03,.07),'AUD.09s':D('AUD/USD','sell',.07,.095),'GBP.12':D('GBP/USD','sell',.108,.13),'EUR.07':D('EUR/USD','sell',.05,.08),'CHF+.08':D('USD/CHF','buy',.07,.09),'EJ+':D('EUR/JPY','buy',.12,.16),'EJ-':D('EUR/JPY','sell',.12,.16),'AUD+.45':D('AUD/USD','buy',.4,.5),'GJ+':D('GBP/JPY','buy',.1,.13)}
print('overlap',{(a,b):len(T[a]&T[b]) for a,b in[('GBP.23','EUR.27'),('GBP.23','AUD.22'),('EUR.27','AUD.22'),('GBP.05s','AUD.09s'),('EUR.07','CHF+.08')]})
def ev(n,A,cond):
    R={t for t in C if bool(cond.get(t,False))}; h=len(A&R); print(f'{n}: actual {len(A)} rule {len(R)} hit {h} recall {h/len(A):.2f} precision {h/max(len(R),1):.2f}')
def F(p): return FT[p].reindex(C).replace([np.inf,-np.inf],np.nan)
def raw(p,n): return S[p].c.pct_change(n).shift(1)*100
import itertools
def scan(n,p,A,sgn):
    s=S[p];pc=s.c.shift(1);cand={}
    for k in(1,2,3,5,10,20): 
        r=(pc/s.c.shift(k+1)-1)*100*sgn
        cand[f'ret{k}']=r
    for k in(5,10,20): cand[f'dMA{k}']=(pc/s.c.rolling(k).mean().shift(1)-1)*100*sgn
    for k in(5,10,20): cand[f'brk{k}']=((s.c.shift(1)/s.c.rolling(k).max().shift(2)-1) if sgn>0 else -(s.c.shift(1)/s.c.rolling(k).min().shift(2)-1))*100
    cand['rng1']=((s.h-s.l)/s.c).shift(1)*100; cand['dow']=pd.Series([t.weekday() for t in s.index],s.index)
    X=pd.DataFrame(cand).reindex(C).dropna(); y=np.array([t in A for t in X.index])
    r=sorted(((max(roc_auc_score(y,X[c]),1-roc_auc_score(y,X[c])),c,round(X[c][y].quantile(.1),2),round(X[c][y].median(),2),round(X[c].median(),2)) for c in X),reverse=True)
    print('##',n,y.sum(),len(y),'top (AUC, feat, p10 traded, med traded, med all; sign=direction traded):',[(round(a,2),*b) for a,*b in r[:5]])
    m=DecisionTreeClassifier(max_depth=2,min_samples_leaf=5,class_weight='balanced',random_state=0)
    P=cross_val_predict(m,X,y,cv=StratifiedKFold(5,shuffle=True,random_state=0),method='predict_proba')[:,1]
    m.fit(X,y);print('  tree CV AUC %.2f'%roc_auc_score(y,P)); print(export_text(m,feature_names=list(X.columns),show_weights=True))
for n,p,s in[('GBP.23','GBP/USD',-1),('EUR.27','EUR/USD',-1),('AUD.22','AUD/USD',-1),('GBP.12','GBP/USD',-1),('GBP.05s','GBP/USD',-1),('EUR.07','EUR/USD',-1),('EJ+','EUR/JPY',1),('EJ-','EUR/JPY',-1),('AUD+.45','AUD/USD',1)]: scan(n,p,T[n],s)
scan('UJ63 buy','USD/JPY',Bb,1); scan('UJ63 sell','USD/JPY',Bs,-1)
