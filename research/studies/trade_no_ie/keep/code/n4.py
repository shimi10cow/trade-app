from trig import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); T3=T(-3); c=DY['NASDAQ100'].c; z=((c-c.rolling(20).mean())/c.rolling(20).std()).shift(1); r=(c.pct_change()*100).shift(1)
Q=A[A.strategy=='F']; print('F by day outside T-3 & z>-1.49');
for d,y in Q.groupby('date'):
    if d not in T3 and z.get(d,0)>-1.49: k=[w for w in bd[(d.year,d.month)]]; print(S_(d),'z',round(z.get(d,0),2),'nas1d',round(r.get(d,0),2),'T',k.index(d)-len(k),'|',' '.join(f"{q.pair[:3]}{q.r:.2f}" for q in y.itertuples()))
for n in('K1','K2'):
    print(n,[(S_(d),*[round(float((DY[p].c.pct_change(k)*100).shift(1).get(d,np.nan)),1) for p in('EUR/JPY','GBP/JPY','EUR/USD','USD/JPY') for k in(1,3)]) for d in sorted(set(A[A.strategy==n].date))])
