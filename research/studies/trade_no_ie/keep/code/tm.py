import pandas as pd,numpy as np,sys
from multiprocessing import Pool
x=pd.read_pickle('work/xf.pkl'); PX={p:pd.read_pickle(f'work/{p}.pkl')['2025-12-25':].open for p in('USDJPY','EURUSD','GBPUSD')}
FA=[('A buy',"USD/JPY","fam.str.startswith('A')"),('B sell',"USD/JPY","fam.str.startswith('B')"),('C',"EUR/USD","fam.str.startswith('C')"),('C',"GBP/USD","fam.str.startswith('C')"),
('D',"GBP/USD","fam.str.startswith('D')&r>.08"),('D05',"GBP/USD","fam.str.startswith('D')&r<.07"),('F',"EUR/USD","fam.str.startswith('F')"),('F',"GBP/USD","fam.str.startswith('F')"),('J',"GBP/USD","fam.str.startswith('J')"),
('G buy',"USD/JPY","fam.str.startswith('G')&dir=='buy'"),('G sell',"USD/JPY","fam.str.startswith('G')&dir=='sell'"),('H',"USD/JPY","fam.str.startswith('H')"),('I',"USD/JPY","fam.str.startswith('I')"),('Z.05',"GBP/USD","fam.str.startswith('Z')&dir=='sell'"),('Z.07',"EUR/USD","fam.str.startswith('Z')&dir=='sell'")]
def go(a):
    n,p,q,tz=a; y=x[(x.pair==p)].query(q,engine='python'); y=y[[d<=pd.Timestamp('2026-08-11').date() for d in y.date]]
    if len(y)<3: return (n,p,tz,len(y),None)
    mult=100 if 'JPY' in p else 1e4; s=PX[p.replace('/','')].tz_convert(tz)
    off=np.arange(-600,1800,5); M=[]
    for d in y.date:
        t=pd.Timestamp(d).tz_localize(tz)+pd.to_timedelta(off,unit='m'); k=s.index.searchsorted(t,side='left'); k=np.clip(k,0,len(s)-1); v=s.values[k].astype(float)
        gap=np.abs((s.index[k]-t).total_seconds())>900; v[gap]=np.nan; M.append(v*mult)
    M=np.array(M); sg=np.where(y.dir=='buy',1,-1)[:,None]; P=y.pips.values[:,None]
    R=[]
    for i in range(len(off)):
        e=sg*(M[:,i+1:]-M[:,[i]])-P       # n x exits
        ok=np.isfinite(e).sum(0)>=.8*len(y)
        with np.errstate(all='ignore'):
            import warnings; warnings.simplefilter('ignore')
            m=np.nanmedian(np.abs(e-np.nanmedian(e,axis=0)),axis=0); b=np.nanmedian(e,axis=0)
            hit=np.nanmean(np.abs(e-b)<1.5,axis=0)
        m[~ok]=np.inf
        if len(m)==0: continue
        for j in np.argsort(m)[:2]: R.append((round(float(m[j]),2),round(float(hit[j]),2),int(off[i]),int(off[i+1+j]),round(float(b[j]),1)))
    R.sort(); f=lambda z:f'{z//60:+d}:{z%60:02d}'
    return (n,p,tz,len(y),[(a,h,f(i),f(j),'cost',b) for a,h,i,j,b in R[:4]])
if __name__=='__main__':
    J=[(n,p,q,tz) for n,p,q in FA for tz in('Asia/Tokyo','Europe/London','America/New_York')]
    with Pool(4) as P:
        for r in P.imap(go,J): print(*r)
