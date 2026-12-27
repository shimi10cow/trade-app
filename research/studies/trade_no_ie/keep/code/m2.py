from trig import *; import pickle,warnings; warnings.simplefilter('ignore')
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); X=set(A[(A.strategy=='M')&(A.pair=='EUR/USD')].date)-{dt.date(2026,12,11)}
days=[d for d in C if not GAP(d) and d<=L_]; y=np.array([d in X for d in days]); F={}
tr=lambda p:pd.concat([DY[p].h-DY[p].l,(DY[p].h-DY[p].c.shift()).abs(),(DY[p].l-DY[p].c.shift()).abs()],axis=1).max(axis=1)
al=['EUR/USD','GBP/USD','AUD/USD','USD/CHF','USD/JPY']; sg={'USD/CHF':1,'USD/JPY':1}
sets={'DXY5':al,'ドル対欧州':['EUR/USD','GBP/USD','USD/CHF'],'EUR+CHF':['EUR/USD','USD/CHF'],'EUR+GBP+AUD+CHF':al[:4],**{p:[p] for p in al}}
for nm,L in sets.items():
    for k in(1,2,3,5):
        for w in(14,20):
            z=pd.concat([sg.get(p,-1)*DY[p].c.diff(k)/tr(p).rolling(w).mean() for p in L],axis=1); 
            for m in('mean','min'): F[f'{nm} {k}d ATR{w} {m}']=getattr(z,m)(axis=1).shift(1).reindex(days).values
        z=pd.concat([sg.get(p,-1)*DY[p].c.pct_change(k)*100 for p in L],axis=1)
        for m in('mean','min'): F[f'{nm} {k}d % {m}']=getattr(z,m)(axis=1).shift(1).reindex(days).values
R=[]
for k,f in F.items():
    f=np.nan_to_num(f,nan=-99)
    for th in np.unique(f[y]): m=f>=th; h=(m&y).sum(); R.append((round(2*h/(m.sum()+y.sum()),2),k,round(float(th),2),int(h),int(m.sum())))
R.sort(reverse=True); print(int(y.sum()),*R[:14],sep='\n')
for k in('EUR+CHF 1d ATR14 min','EUR/USD 1d ATR14 min','USD/CHF 1d ATR14 min','DXY5 1d % mean','DXY5 1d ATR14 mean'):
    f=np.nan_to_num(F[k],nan=-99); o=np.argsort(-f)[:26]; print(k,[(S_(days[i]),round(float(f[i]),2),'●' if y[i] else '') for i in o])
print({S_(days[i]):{k:round(float(F[k][i]),2) for k in('EUR/USD 1d % min','USD/CHF 1d % min','GBP/USD 1d % min','AUD/USD 1d % min','USD/JPY 1d % min')} for i in np.where(y)[0]})
