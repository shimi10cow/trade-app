import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('z60.py').read().split("if __name__=='__main__':\n    print('bars'")[0])
def zz(p,k=1,N=60): r=DX[p].c.pct_change(k); return r/r.rolling(N).std()
E_=[]
sgn={'EUR/USD':-1,'GBP/USD':-1,'AUD/USD':-1,'USD/CHF':1,'USD/JPY':1}
for k in(1,2,3,5):
    E_.append((f'ドル指数(5通貨) {k}d σ60',sum(s*zz(p,k) for p,s in sgn.items())/5)); E_.append((f'ドル指数(4通貨円抜き) {k}d',sum(s*zz(p,k) for p,s in list(sgn.items())[:4])/4))
    E_.append((f'ユーロ強さ {k}d',(zz('EUR/USD',k)+zz('EUR/GBP',k)+zz('EUR/JPY',k)+zz('EUR/AUD',k))/4)); E_.append((f'円クロス平均 {k}d',(zz('USD/JPY',k)+zz('EUR/JPY',k)+zz('GBP/JPY',k))/3))
E_=[(a,b.shift(1)) for a,b in E_]
for p in DX:
    d=DX[p]; q=p.replace('/',''); E_.append((q+' 終値位置',((d.c-d.l)/(d.h-d.l)).shift(1))); E_.append((q+' MA200比',(d.c/d.c.rolling(200).mean()-1).shift(1))); E_.append((q+' MA50比',(d.c/d.c.rolling(50).mean()-1).shift(1))); E_.append((q+' 20d高値から',(d.c/d.h.rolling(20).max()-1).shift(1))); E_.append((q+' σ20/σ60',(d.c.pct_change().rolling(20).std()/d.c.pct_change().rolling(60).std()).shift(1)))
E_.append(('日',pd.Series({d:d.day for d in C}))); E_.append(('曜日',pd.Series({d:d.weekday() for d in C}))); E_.append(('月末まで営業日',pd.Series({d:len(v)-v.index(d) for v in bd.values() for d in v})))
FE=FE+E_
Z=lambda p,k,N:zz(p,k,N).shift(1); fz=lambda s,t:{d for d in C if d<=L1 and s.get(d,9)<=t}
nzc=((DX['NASDAQ100'].c-DX['NASDAQ100'].c.rolling(20).mean())/DX['NASDAQ100'].c.rolling(20).std()).shift(1)
P1={'G5買':fz(Z('NASDAQ100',1,60),-1.46),'F豪(T3除く)':fz(nzc,-1.5),'J':fz(Z('GBP/USD',1,60),-.9),'K1':fz(Z('GBP/JPY',3,120),-1.3),'F欧のみ':fz(Z('EUR/USD',1,60),-1.9),'M':fz(Z('EUR/USD',1,60),-1.0),'K2':{d for d in C if d<=L1 and Z('EUR/USD',3,60).get(d,0)>=.8}}
def two(kv):
    k,f=kv; X,exc=TT[k]; f=sorted(f-exc); X=X-exc; X={d for d in X if d<=L1}; y=np.array([d in X for d in f]); yr=np.array([d.year for d in f]); R=[]
    for n_,z in FE:
        v=np.array([z.get(d,np.nan) for d in f],float)
        for sg in(1,-1):
            w=np.nan_to_num(v*sg,nan=-9e9)
            for t in np.unique(w[y]):
                q=w>=t; h=(q&y).sum(); R.append((round(2*h/(q.sum()+len(X)),3),n_,'>=' if sg>0 else '<=',round(float(t*sg),2),f'{h}/{q.sum()}',[f'{(q&y&(yr==u)).sum()}/{(q&(yr==u)).sum()}' for u in(2025,2026)]))
    R.sort(key=lambda x:-x[0]); o=[];s=set()
    for r in R:
        if r[1] not in s: s.add(r[1]); o.append(r)
    return k,f'{y.sum()}/{len(f)}({len(X)})',{'月火水木金'[w]:f"{sum(a and d.weekday()==w for a,d in zip(y,f))}/{sum(d.weekday()==w for d in f)}" for w in range(5)},o[:7],[S_(d) for d,a in zip(f,y) if not a]
if __name__=='__main__':
    with Pool(4) as pl:
        for k,a,wd,o,m in pl.imap(two,list(P1.items())): print('##',k,a,wd); [print('  ',*r) for r in o]; print('   空振り',' '.join(m) if len(m)<=30 else len(m))
    with Pool(4) as pl:
        FE_=FE
        for k,n_,R in pl.imap(scan,[(k,TT[k]) for k in('J','K1','K2','M','F欧のみ')]): print('単独',k,n_); [print('  ',*r) for r in R[:3]]
