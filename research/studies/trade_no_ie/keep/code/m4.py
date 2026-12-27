from trig import *; import pickle,warnings; warnings.simplefilter('ignore')
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); X=set(A[(A.strategy=='M')&(A.pair=='EUR/USD')].date)-{dt.date(2026,12,11)}
days=[d for d in C if not GAP(d) and d<=L_]; y=np.array([d in X for d in days]); F={}
sg={'USD/CHF':1,'USD/JPY':1,'NASDAQ100':1}; G=lambda s:s.shift(1).reindex(days).values
for p in('EUR/USD','USD/CHF','GBP/USD','AUD/USD','USD/JPY','NASDAQ100','EUR/GBP','EUR/JPY'):
    d=DY[p]; s=sg.get(p,-1); pc=d.c.shift(); t=pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1); n=p[:7]; rg=d.h-d.l
    for w in(5,10,14,20): F[f'{n} range/ATR{w}']=G(rg/t.rolling(w).mean()); F[f'{n} range/前日までATR{w}']=G(rg/t.rolling(w).mean().shift()); F[f'{n} body/ATR{w}']=G(s*(d.c-d.o)/t.rolling(w).mean()); F[f'{n} body/前日までATR{w}']=G(s*(d.c-d.o)/t.rolling(w).mean().shift())
    F[f'{n} body比率']=G(s*(d.c-d.o)/rg); F[f'{n} 終値端']=G((d.c-d.l)/rg if s>0 else (d.h-d.c)/rg)
    for w in(5,10,20,50): F[f'{n} {w}日ブレイク']=G(s*(d.c-(d.h.shift().rolling(w).max() if s>0 else d.l.shift().rolling(w).min()))/t.rolling(14).mean())
    for k in(1,2,3,5,10,20): F[f'{n} {k}d/ATR']=G(s*(d.c-d.c.shift(k))/t.rolling(14).mean())
    for w in(5,10,20,50): F[f'{n} MA{w}']=G(s*(d.c-d.c.rolling(w).mean())/t.rolling(14).mean())
def run_(y,top=0):
    B=[];N=[]
    for k,f in F.items():
        f=np.nan_to_num(f,nan=-99)
        v=np.sort(f[y]); 
        for th in np.unique(v[:4]): B.append(f>=th); N.append(f'{k}>={th:.2f}')
        for th in np.unique(v[-4:]): B.append(f<=th); N.append(f'{k}<={th:.2f}')
    B=np.array(B,np.float32); tp=(B*y)@B.T; al=B@B.T; f1=np.triu(2*tp/(al+y.sum())); 
    if not top: return round(float(f1.max()),2)
    o=[];seen=set()
    for q in np.argsort(f1,axis=None)[::-1]:
        i,j=divmod(int(q),len(N)); 
        ke=(N[i].split('ATR')[0],N[j].split('ATR')[0])
        if ke in seen: continue
        seen.add(ke); m=(B[i]*B[j])>0; o.append((round(float(f1[i,j]),2),N[i],N[j],int((m&y).sum()),int(m.sum()),[S_(days[z]) for z in np.where(m&~y)[0]],'miss',[S_(days[z]) for z in np.where(~m&y)[0]]))
        if len(o)>=top: return o
print(int(y.sum())); [print(*q) for q in run_(y,12)]
r=np.random.default_rng(0); print('null',[run_(r.permutation(y)) for _ in range(12)])
