import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('predall.py').read())
N=DY['NASDAQ100']; c=N.c; dd=lambda k:sh((c/c.rolling(k).max()-1)*100)
X={'ret1':na,'atr':nA,'z20':nz,'ret5':n5,'cp':cp,'ret2':sh(c.pct_change(2)*100),'ret3':sh(c.pct_change(3)*100),'dd20':dd(20),'body':sh((N.c/N.o-1)*100),'rng':sh((N.h-N.l)/N.c*100),'ma200':sh(c/c.rolling(200).mean()-1),'rsi3':sh(100-100/(1+c.diff().clip(lower=0).rolling(3).mean()/(-c.diff().clip(upper=0)).rolling(3).mean())),'usdjpy1':sh(u.pct_change()*100),'low5':sh(c-c.rolling(5).min()),'low10':sh(c-c.rolling(10).min()),'low20':sh(c-c.rolling(20).min())}
act_=set(A[(A.strategy=='H')&(A.pair=='NASDAQ100')&(A.dir=='buy')].date)
fire=[d for d in days if na.get(d,0)<=-2.0]; print(len(act_),'fires -2.0',len(fire),'act min',max(na.get(d,0) for d in act_))
R_=[]
for k,s in X.items():
    v=np.array([s.get(d,np.nan) for d in fire],float); a=np.array([d in act_ for d in fire])
    for t in np.unique(v[~np.isnan(v)]):
        for sg in(1,-1):
            q=(v*sg>=t*sg); h=(q&a).sum(); F=2*h/(q.sum()+len(act_)); R_.append((round(F,3),k,'>=' if sg>0 else '<=',round(float(t),2),int(h),int(q.sum())))
for x in sorted(R_,reverse=True)[:14]: print(x)
print('wd',collections.Counter((d.weekday(),d in act_) for d in fire))
print(pd.DataFrame({k:[round(float(s.get(d,np.nan)),2) for d in fire] for k,s in X.items()},index=[S_(d)+('●' if d in act_ else '') for d in fire]).to_string())
