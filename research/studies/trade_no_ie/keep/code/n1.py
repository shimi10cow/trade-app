# time search for A3/A4/M with permutation null
from trig import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); rng=np.random.default_rng(0)
def grid(legs,tz,off):
    return np.concatenate([(1 if s=='buy' else -1)*px(p,ds,tz,off) for p,s,ds,_ in legs]).astype(np.float32)
def best(V,q,cap,tol=1.5):
    N=V.shape[1]; B=[]
    for i in range(N-6):
        x=V[:,i+6:min(N,i+cap)]-V[:,[i]]-q[:,None]-2.1; h=(np.abs(x)<tol).sum(0)
        if len(h): j=int(h.argmax()); B.append((int(h[j]),i,i+6+j))
    return sorted(B,reverse=True)[:3]
def job(a):
    n,legs,tz,seed=a; off=np.arange(-2880,4320,10); V=grid(legs,tz,off); q=np.concatenate([l[3] for l in legs])
    if seed: q=rng.permutation(q) if seed==0 else np.random.default_rng(seed).permutation(q)
    b=best(V,q,300); return n,tz,seed,len(q),[(h,fm(int(off[i])),fm(int(off[j]))) for h,i,j in b]
def leg(n,p,s,f=lambda d:True):
    y=A[(A.strategy==n)&(A.pair==p)&(A.dir==s)&A.pips.notna()&(A.date<=L_)]; y=y[[f(d) for d in y.date]]; return (p,s,list(y.date),y.pips.values)
nas=set(A[A.pair=='NASDAQ100'].date)
S_1={'A3':[leg('A3',UJ,'buy')],'A3+A4':[leg('A3',UJ,'buy'),leg('A4',UJ,'buy')],'M両方':[leg('M','EUR/USD','sell'),leg('M','USD/CHF','buy',lambda d:d not in nas)],'M CHF':[leg('M','USD/CHF','buy',lambda d:d not in nas)]}
if __name__=='__main__':
    J=[(n,l,tz,s) for n,l in S_1.items() for tz in('JST','NY') for s in(0,1,2,3,4)]
    with Pool(4) as P:
        for r in P.imap(job,J,chunksize=1): print(*r[:4],r[4][:3] if r[2]==0 else r[4][0][0])
