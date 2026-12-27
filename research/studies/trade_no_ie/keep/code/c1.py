import pandas as pd,numpy as np,pickle,datetime as dt,itertools,warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
DX=pd.read_pickle('w25/dx.pkl'); A=pd.read_pickle('w25/final.pkl'); L1=dt.date(2026,12,10)
C=[d for d in DX['EUR/USD'].index if dt.date(2025,1,1)<=d<=L1 and d.weekday()<5]
def feats():
    F={}; g=lambda s:s.shift(1).reindex(C).ffill().values.astype(float); X=dict(DX)
    # indices: average log return vs others
    P={'USD':[('EUR/USD',-1),('GBP/USD',-1),('AUD/USD',-1),('USD/JPY',1),('USD/CHF',1)],'JPY':[('USD/JPY',-1),('EUR/JPY',-1),('GBP/JPY',-1)],'EUR':[('EUR/USD',1),('EUR/JPY',1),('EUR/GBP',1),('EUR/AUD',1)],'GBP':[('GBP/USD',1),('GBP/JPY',1),('EUR/GBP',-1)]}
    ser={p:np.log(D.c) for p,D in X.items()}
    for k,v in P.items(): ser['強'+k]=sum(s*np.log(X[p].c).diff() for p,s in v).div(len(v)).cumsum()
    for p,l in ser.items():
        r=l.diff()
        for k in(1,2,3,5,10,20):
            m=l.diff(k); F[f'{p} {k}日変化%']=g(m*100)
            for n in(20,60): F[f'{p} {k}日変化/σ{n}']=g(m/r.rolling(n).std())
        for n in(10,20,25,50,75,100,200):
            c=np.exp(l); F[f'{p} SMA{n}乖離%']=g((c/c.rolling(n).mean()-1)*100)
            if n<=75: F[f'{p} z{n}']=g((c-c.rolling(n).mean())/c.rolling(n).std())
            F[f'{p} {n}日高値比%']=g((c/c.rolling(n).max()-1)*100); F[f'{p} {n}日安値比%']=g((c/c.rolling(n).min()-1)*100)
        for n in(2,5,14):
            u=r.clip(lower=0).rolling(n).mean(); q=(-r).clip(lower=0).rolling(n).mean(); F[f'{p} RSI{n}']=g(100*u/(u+q))
        for n in(5,10,20): F[f'{p} vol{n}']=g(r.rolling(n).std()*1e4)
        if p in X:
            D=X[p]; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); at=tr.rolling(14).mean()
            for k in(1,2,3,5): F[f'{p} {k}日変化/ATR14']=g((D.c-D.c.shift(k))/at)
            F[f'{p} レンジ/ATR']=g(tr/at)
    return F
F=feats(); K=list(F); M=np.array([F[k] for k in K]); ca=np.array(C)
def scan(y,base,top=6):
    """best single threshold & best pair (AND) by F1, on base mask"""
    y=y&base; P=y.sum(); R=[]; cand=[]
    for i in range(len(K)):
        x=M[i]
        for s in(1,-1):
            v=np.where(np.isnan(x),-9e9,s*x); 
            for th in np.unique(np.quantile(v[y],[0,.03,.06,.1,.15,.2,.3])):
                f=(v>=th)&base; tp=(f&y).sum(); R.append((2*tp/(f.sum()+P),tp,f.sum(),i,s,th))
    R.sort(key=lambda r:-r[0]); one=R[:top]; seeds=[]; u=set()
    for r in sorted(R,key=lambda r:-float(r[1]/P>=.9)*r[0]-.001*r[0]):
        if (r[3],r[4]) not in u: u.add((r[3],r[4])); seeds.append(r)
        if len(seeds)>=25: break
    two=[]
    for r in seeds:
        f0=(np.where(np.isnan(M[r[3]]),-9e9,r[4]*M[r[3]])>=r[5])&base
        for i in range(len(K)):
            for s in(1,-1):
                v=np.where(np.isnan(M[i]),-9e9,s*M[i]); yy=v[y&f0]
                for th in np.quantile(yy,[0,.05,.1]) if len(yy) else []:
                    f=f0&(v>=th); tp=(f&y).sum(); two.append((2*tp/(f.sum()+P),tp,f.sum(),r,i,s,th))
    two.sort(key=lambda r:-r[0]); return P,one,two[:top]
fm=lambda i,s,t:f"{K[i]}{'≥' if s>0 else '≤'}{s*t:.3g}"
def run(a):
    n,y,b=a; P,o,t=scan(y,b); out=[f'== {n} 実際{P} 対象日{b.sum()}']; u=set()
    for r in o: out.append(f'  1条件 F1 {r[0]:.3f} 的中{r[1]}/発火{r[2]} {fm(*r[3:])}')
    for r in t: out.append(f'  2条件 F1 {r[0]:.3f} 的中{r[1]}/発火{r[2]} {fm(*r[3][3:])} & {fm(*r[4:])}')
    return '\n'.join(out)
if __name__=='__main__':
    dd=lambda s,p=None,q=None:np.isin(ca,list({r.date for r in A[(A.strategy==s)].itertuples() if (p is None or r.pair==p) and (q is None or r.dir==q)}))
    mon={}; [mon.setdefault((d.year,d.month),[]).append(d) for d in C]; full=[v for v in mon.values()]; T3={v[-3] for k,v in mon.items() if k!=(2026,12)}
    norm=np.array([d not in T3 and not(d.month==12 and d.day>=15) for d in C]); al=np.ones(len(C),bool); wd=np.array([d.weekday() for d in C]); day=np.array([d.day for d in C]); au=dd('F','AUD/USD')
    J=[('F③(豪ドルの日)',au,norm),('F④(ユーロのみの日)',dd('F','EUR/USD')&~au&norm,norm&~au),('N',dd('N'),al),('K2',dd('K2'),al),('J',dd('J'),al),('K1 月木',dd('K1'),wd<4),('L 25日~',dd('L'),day>=25),('M',dd('M'),al)]
    print('特徴',len(K),'日',len(C))
    with Pool(3) as p:
        for s in p.imap(run,J,chunksize=1): print(s,flush=True)
