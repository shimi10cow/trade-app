import pickle; from trig import *
A=pickle.load(open('w25/lab2.pkl','rb')); M=A[(A.strategy=='M')&A.date.map(lambda d:d not in(dt.date(2025,1,28),dt.date(2025,3,11)))]
print(len(M),M.groupby(['yr','pair']).pl.agg(['size','sum']),M.pl.sum()); V=px('USD/CHF',[dt.date(2025,1,28),dt.date(2025,3,11)],'JST',np.array([480,1740,1680])); print(V-V[:,[0]])
r=M.pivot(index='date',columns='pair',values='lot'); r['ratio']=r['USD/CHF']/r['EUR/USD']; r['EURUSD']=[DY['EUR/USD'].c.asof(d) if d in DY['EUR/USD'].index else DY['EUR/USD'].c[DY['EUR/USD'].index<=d].iloc[-1] for d in r.index]; print(r.round(3))
