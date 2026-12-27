import pandas as pd,numpy as np,pickle
A=pd.read_pickle('w25/final.pkl')
from uni import DY
cl={p:DY[p].c for p in DY}; at=lambda p,d:(lambda s:s.values[max(np.searchsorted(s.index.values,d)-1,0)])(cl[p])
def base(p,d): u=at('USD/JPY',d); return u*({'EUR':at('EUR/USD',d),'GBP':at('GBP/USD',d),'AUD':at('AUD/USD',d)}.get(p[:3],1))
if __name__=='__main__':
    o={}; T=[0,0]
    for (n,p),g in A[A.lot.notna()&~A.strategy.isin(['C','D','H','S'])].groupby(['strategy','pair']):
        b=g.day_start_balance.values; x=np.array([base(p,d) for d in g.date]); lv=g.lot.values*1e5*x/b; m=np.median(lv); best=max((int((np.abs(np.floor(k*b/1e5/x*100+1e-9)/100-g.lot.values)<.011).sum()),int((np.abs(np.floor(k*b/1e5/x*100+1e-9)/100-g.lot.values)<.004).sum()),round(float(k),3)) for k in np.arange(m*.96,m*1.05,.005)); o[n,p]=best[2]; T[0]+=best[0]; T[1]+=len(g); print(n,p,'倍率',round(m,3),'採用',best[2],f'ぴったり{best[1]} ±0.01以内{best[0]}/{len(g)}')
    print('±0.01以内 合計',T); pickle.dump(o,open('w25/lev.pkl','wb'))
