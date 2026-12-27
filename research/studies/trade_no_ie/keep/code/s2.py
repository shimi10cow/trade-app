from trig import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10)
def f(a):
    n,p,s=a; y=A[(A.strategy==n)&(A.pair==p)&(A.dir==s)&A.pips.notna()&(A.date<=L_)]
    if len(y)<4: return n,p,s,len(y),[]
    sg=1 if s=='buy' else -1; q=y.pips.values; R=[]
    for tz in('JST','LDN','NY'):
        o=np.arange(-960,2400,15); V=sg*px(p,y.date,tz,o)
        for i in range(len(o)):
            x=V[:,i+2:]-V[:,[i]]; e=x-q[:,None]-2.3; m=np.nanmedian(np.abs(e),axis=0)+np.nanpercentile(np.abs(e),75,axis=0); m[np.isnan(x).mean(0)>.2]=99
            j=int(np.nanargmin(m)) if len(m) else 0
            if len(m): R.append((round(float(m[j]),1),tz,fm(int(o[i])),fm(int(o[i+2+j]))))
    R.sort(); return n,p,s,len(y),R[:4],[(S_(d),round(float(v),0)) for d,v in zip(y.date,q)] if len(y)<12 else ''
if __name__=='__main__':
    with Pool(4) as P:
        for r in P.map(f,[('A3',UJ,'buy'),('A2',UJ,'buy'),('M','EUR/USD','sell'),('M','USD/CHF','buy'),('L','GBP/JPY','buy'),('K2','EUR/JPY','sell'),('H','USD/CHF','buy'),('H','USD/CHF','sell'),('N','GBP/USD','sell'),('N2','GBP/USD','buy'),('N2','EUR/GBP','sell'),('A4',UJ,'buy')]): print(*r)
