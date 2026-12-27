import pickle,pandas as pd,numpy as np,datetime as dt,sys
from multiprocessing import Pool
A,M1,DY,mk,see,new=pickle.load(open('w25/uni.pkl','rb'))
TZ={'JST':'Asia/Tokyo','NY':'America/New_York','LDN':'Europe/London'}
IX={p:(M1[p].index.asi8//{'ns':10**9,'us':10**6,'ms':1000,'s':1}[M1[p].index.unit]) for p in M1}; OP={p:M1[p].open.values for p in M1}
cl=lambda p,d:(lambda s:s[s.index<=d].iloc[-1])(DY[p].c)
def pip(r):
    if not(r.lot==r.lot) or not(r.pl==r.pl) or not isinstance(r.pair,str): return np.nan
    J=cl('USD/JPY',r.date); q=r.pair[-3:]
    if r.pair=='NASDAQ100': return r.pl/r.lot/J   # USD per lot  (points x contract)
    c={'JPY':1,'USD':J,'CHF':J/cl('USD/CHF',r.date),'GBP':J*cl('GBP/USD',r.date),'AUD':J*cl('AUD/USD',r.date)}[q]
    return r.pl/(r.lot*1e5*c)*(100 if q=='JPY' else 1e4)
A['pips']=A.apply(pip,axis=1); mult=lambda p:100 if 'JPY' in p else 1 if p=='NASDAQ100' else 1e4
def px(p,days,tz,off):
    t=np.array([[int(x.timestamp()) for x in (pd.Timestamp(d)+pd.to_timedelta(off,unit='m')).tz_localize(TZ[tz],ambiguous=True,nonexistent='shift_forward')] for d in days])
    k=np.clip(np.searchsorted(IX[p],t),0,len(IX[p])-1); v=OP[p][k].astype(float); v[np.abs(IX[p][k]-t)>1200]=np.nan; return v*mult(p)
def solve(y,p,tzs=('JST','NY','LDN'),lo=-960,hi=2160,step=30,tol=1.0,top=3,rounds=3,refine=True):
    y=y[y.pips.notna()&(y.date<=dt.date(2026,12,10))]; out=[]
    left=np.ones(len(y),bool); off=np.arange(lo,hi+1,step); sg=np.where(y.dir=='buy',1,-1)[:,None]; P=y.pips.values[:,None]; X={z:px(p,y.date,z,off) for z in tzs}
    costs=np.array([1.5,2.2,3.0]) if p!='NASDAQ100' else np.array([2.0])
    for rd in range(rounds):
        r=[]
        for z in tzs:
            M=X[z]
            for i in range(len(off)-1):
                e=sg*(M[:,i+1:]-M[:,[i]])-P
                for c in costs:
                    h=((np.abs(e-c)<tol)&left[:,None]).sum(0); j=int(h.argmax()); r.append((int(h[j]),z,int(off[i]),int(off[i+1+j]),float(c)))
        r.sort(reverse=True,key=lambda q:(q[0],-(q[3]-q[2]))); b=r[0]
        i=list(off).index(b[2]);j=list(off).index(b[3]); e=(sg[:,0]*(X[b[1]][:,j]-X[b[1]][:,i])-P[:,0]); hit=(np.abs(e-b[4])<tol)&left
        c=round(float(np.median(e[hit])),2) if hit.any() else 0
        others=[(q[0],q[1],fm(q[2]),fm(q[3])) for q in r[1:12] if q[1]!=b[1]][:2]
        out.append((b[1],fm(b[2]),fm(b[3]),f'{hit.sum()}/{left.sum()}','cost',c,'2nd',others,[d for d,h in zip(y.date,hit) if h])); left&=~hit
        if left.sum()<4 or hit.sum()<3: break
    return out,[d for d,l in zip(y.date,left) if l]
def fm(m): d,q=divmod(m,1440); return f'{q//60:02d}:{q%60:02d}'+(f'({d:+d}d)' if d else '')
BD=[(.04,.0785),(.0785,.112),(.112,.165),(.165,.215),(.215,.302),(.302,.36),(.4,.56),(.6,.72)]
def job(a):
    p,s,(l,h)=a; y=A[(A.pair==p)&(A.dir==s)&(A.r>=l)&(A.r<h)]
    if len(y)<4: return None
    return a,len(y),solve(y,p,tol=1.0 if p!='NASDAQ100' else 8,step=30)
if __name__=='__main__':
    J=[(p,s,b) for p in M1 for s in('buy','sell') for b in BD]
    with Pool(4) as P:
        for r in P.imap(job,J):
            if r is None: continue
            a,n,(o,left)=r; print('\n##',a[0],a[1],a[2],'n',n)
            for q in o: print('   ',*q[:8])
