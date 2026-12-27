"""hourly floating equity: user EAs / new 24 / both. fractions of equity, compounded hour by hour"""
import pandas as pd,numpy as np
U=pd.read_pickle('ub_user.pkl'); M=pd.read_pickle('ub_new.pkl')
A,B=pd.Timestamp('2017-07-01'),pd.Timestamp('2026-11-01'); G=pd.date_range(A,B+pd.Timedelta(days=150),freq='h'); n=len(G); PX={}
def px(s):
    if s in PX: return PX[s]
    f={'XAUUSD':'GOLD','XAGUSD':'SILVER','NASDAQ100':'US100'}.get(s,s.replace('/','')); o={}
    try:
        d=pd.read_csv(f'ub/{f}.csv.gz',usecols=['time','close']); d['time']=pd.to_datetime(d.time); d=d.set_index('time').close
    except FileNotFoundError:
        d=pd.read_parquet(f'lx/{f}.parquet').close; d.index=d.index.tz_convert('Europe/Athens').tz_localize(None); d=d.sort_index()
    if f=='SILVER':
        z=pd.read_csv('ub/xag.zip',dtype={'<TIME>':str,'<DTYYYYMMDD>':str}); t=pd.to_datetime(z['<DTYYYYMMDD>']+z['<TIME>'].str.zfill(4),format='%Y%m%d%H%M').dt.tz_localize('UTC').dt.tz_convert('Europe/Athens').dt.tz_localize(None)
        x0=pd.Timestamp('2018-09-01'); z=pd.Series(z['<CLOSE>'].values,index=t); d=pd.concat([z[z.index<x0],d[d.index>=x0]]).sort_index()
    i=np.searchsorted(d.index.values,(G-pd.Timedelta(minutes=15)).values,side='right')-1; PX[s]=np.where(i>=0,d.values[np.maximum(i,0)],np.nan); return PX[s]
def path(D,val):
    cash=np.zeros(n); fl=np.zeros(n)
    for r in D.itertuples():
        i=G.searchsorted(r.t); j=min(G.searchsorted(r.et),n-1); f,p=val(r); fl[i:j]+=np.nan_to_num(f(i,j)); cash[j]+=p
    return np.diff(np.r_[0,cash.cumsum()+fl])
def vu(r):
    risk=abs(r.entry-r.sl) if r.sl else np.nan
    return (lambda i,j:np.maximum(r.side*(px(r.sym)[i:j]-r.entry)/risk,-1.3)),r.R
def vn(r):
    s=1 if r.dir in('buy','買い','B') else -1; q=px(r.pair); m=100 if r.pair.endswith('JPY') else 1e4
    lim=-40 if r.s=='B' else -157.5
    if r.pair=='NASDAQ100': return (lambda i,j:s*(q[i:j]/r.entry-1)*1e4*r.ypp/1e6),r.p
    return (lambda i,j:(np.maximum(s*(q[i:j]-r.entry)*m,lim)-r.cost)*r.ypp/1e6),r.p
print(M.dir.unique()); u=path(U,vu); w=path(M,vn); print('検算',round(u.sum(),1),round(U.R.sum(),1),round(w.sum(),3),round(M.p.sum(),3))
yr=(B-A).days/365.25; O=[]
for nm,a,b in(('自分0.5%',.005,0),('自分1%',.01,0),('新 半分',0,.5),('新 作者ロット',0,1),('合算0.5%+半分',.005,.5),('合算1%+半分',.01,.5)):
    g=a*u+b*w; e=np.cumprod(1+g); pk=np.maximum.accumulate(np.maximum(e,1)); dd=e/pk-1; k=dd.argmin(); hi=np.where(e>=pk)[0]; day=pd.Series(g,G).resample('D').sum(); gap=np.diff(np.r_[hi,n-3600]).max()/24
    O.append(dict(n=nm,年利=round((e[-1]**(1/yr)-1)*100),DD含み=round(dd.min()*100,1),いつ=str(G[k])[:10],最長日=round(gap),最悪日=round(day.min()*100,1),日付=str(day.idxmin())[:10],PFなし=''))
print(pd.DataFrame(O).to_string()); np.savez_compressed('ub_paths.npz',u=u,w=w)
print('日の相関',round(np.corrcoef(pd.Series(u,G).resample('D').sum(),pd.Series(w,G).resample('D').sum())[0,1],3))
