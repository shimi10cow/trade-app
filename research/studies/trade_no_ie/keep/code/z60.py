import io,contextlib,sys,glob
with contextlib.redirect_stdout(io.StringIO()): exec(open('g5b.py').read().split("F={}")[0])
from multiprocessing import Pool
# extended daily bars from 5-min
def ext(p):
    code='NAS100USD' if p=='NASDAQ100' else p.replace('/','')
    fs=[f for f in glob.glob(f'oa5/*{code}*') if '2024' in f or '2023' in f]
    if not fs: return p,None
    d=pd.concat([pd.read_parquet(f) for f in sorted(fs)]).drop_duplicates('time').sort_values('time'); d.index=pd.to_datetime(d.time,unit='s',utc=True); d=d['2023-06-01':'2024-11-10']
    k=(d.index.tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).date; g=d.groupby(k).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last')); return p,g[[x.weekday()<5 for x in g.index]]
import os
if os.path.exists('w25/dx.pkl'): DX=pickle.load(open('w25/dx.pkl','rb'))
else:
    with Pool(4) as pl: e=dict(pl.map(ext,list(M1)))
    DX={}
    for p in M1:
        n_=DY[p][['o','h','l','c']]; o_=e[p]; DX[p]=pd.concat([o_[[x<n_.index[0] for x in o_.index]],n_]) if o_ is not None else n_
    pickle.dump(DX,open('w25/dx.pkl','wb'))
def dset(r,p,s): return set(A[(A.strategy==r)&(A.pair==p)&(A.dir==s)].date)
TT={'G5買':(X_['buy'],ex['buy']),'G5売':(X_['sell'],ex['sell']),'H買':(dset('H','NASDAQ100','buy'),set()),'H売':(dset('H','NASDAQ100','sell'),set()),
 'F豪(T3除く)':(dset('F','AUD/USD','sell'),T(-3)),'J':(dset('J','GBP/USD','sell'),set()),'K1':(dset('K1','EUR/JPY','buy'),set()),'K2':(dset('K2','EUR/JPY','sell'),set()),'N豪':(dset('N','AUD/USD','sell'),set()),'M':(dset('M','EUR/USD','sell'),set()),'L':(dset('L','GBP/JPY','buy'),{d for d in C if d.day<25}),
 'F欧のみ':(dset('F','EUR/USD','sell')-dset('F','AUD/USD','sell'),T(-3)|{d for d in C if d.month==12 and d.day>=15}|dset('F','AUD/USD','sell'))}
def feats():
    for p in DX:
        c=DX[p].c; q=p.replace('/','')
        for k in(1,2,3,5,10,20):
            r=(c.pct_change(k)*100)
            yield f'{q} {k}d%',r
            for N in(20,40,60,90,120,250):
                s=r.rolling(N,min_periods=int(N*.8)).std(); yield f'{q} {k}d/σ{N}',r/s
                if k==1: yield f'{q} {k}d/σ{N}前日まで',r/s.shift(1); yield f'{q} {k}d z{N}(平均引く)',(r-r.rolling(N,min_periods=int(N*.8)).mean())/s
        for N in(10,20,50,60,100): yield f'{q} 終値z{N}',(c-c.rolling(N).mean())/c.rolling(N).std()
def scan(kv):
    k,(X,exc)=kv; days_=[d for d in C if d<=L1 and d not in exc]; y=np.array([d in X for d in days_]); yr=np.array([d.year for d in days_]); R=[]
    for n_,z in FE:
        v=z.reindex(days_).values if 0 else np.array([z.get(d,np.nan) for d in days_],float)
        for sg in(1,-1):
            w=np.nan_to_num(v*sg,nan=-9e9); o=np.argsort(-w,kind='stable'); cy=np.cumsum(y[o]); f=2*cy/(np.arange(1,len(o)+1)+y.sum()); f[np.r_[w[o][1:]==w[o][:-1],False]]=0; j=int(f.argmax())
            q=w>=w[o][j]; R.append((round(float(f[j]),3),n_,'>=' if sg>0 else '<=',round(float(w[o][j]*sg),2),f'{int(cy[j])}/{j+1}',[f'{int((q&y&(yr==u)).sum())}/{int((q&(yr==u)).sum())}({int((y&(yr==u)).sum())})' for u in(2025,2026)]))
    R.sort(key=lambda x:-x[0]); return k,int(y.sum()),R[:7]
FE=[(n_,z.shift(1)) for n_,z in feats()]
if __name__=='__main__':
    print('bars',{p:(len(DX[p]),str(DX[p].index[0])) for p in list(DX)[:2]})
    with Pool(4) as pl:
        for k,n_,R in pl.imap(scan,list(TT.items())): print('##',k,'実際',n_); [print('  ',*r) for r in R]
