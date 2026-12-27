import pandas as pd,numpy as np,datetime as dt
S=pd.read_pickle('mae.pkl').reset_index(drop=True); y=np.array([d.year for d in S.date]); N={'NASDAQ100':'US100'}
C={}
for p in S.pair.unique():
    d=pd.read_parquet(f"lx/{N.get(p,p.replace('/',''))}.parquet"); x=d.resample('15min').agg(dict(open='first',high='max',low='min',close='last')).dropna(); t=x.index.as_unit('s').asi8
    k=(x.index.tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).normalize(); g=x.groupby(k).agg(h=('high','max'),l=('low','min'),c=('close','last')); g=g[g.index.dayofweek<5]; tr=np.maximum(g.h,g.c.shift())-np.minimum(g.l,g.c.shift()); atr=tr.rolling(14).mean(); g['atr']=atr/g.c; g['vr']=g.atr/g.atr.rolling(250,min_periods=120).median(); g['ma']=(g.c-g.c.rolling(20).mean())/(g.atr*g.c); g['ma100']=(g.c-g.c.rolling(100).mean())/(g.atr*g.c); g['d1']=g.c.diff()/(g.atr*g.c); g['d5']=g.c.diff(5)/(g.atr*g.c); C[p]=(t,x.close.values,np.array(g.index.values.astype('datetime64[D]')),g.shift(1))
F={k:np.full(len(S),np.nan) for k in('相場の荒れ具合(ふだん比)','20日平均からの位置(取引の向き)','100日平均からの位置(取引の向き)','前日の動き(取引の向き)','5日間の動き(取引の向き)','直前3時間の動き(取引の向き)','直前24時間の動き(取引の向き)')}; K=list(F)
for p,g in S.groupby('pair'):
    t,c,dd,D=C[p]; s=np.where(g.dir=='buy',1,-1); i=g.index.values; sd=(pd.to_datetime(g.t0.values,unit='s',utc=True).tz_convert('America/New_York')+pd.Timedelta(hours=7)).tz_localize(None).normalize().values.astype('datetime64[D]'); j=np.searchsorted(dd,sd); j=np.minimum(j,len(dd)-1); q=D.iloc[j]; F[K[0]][i]=q.vr.values
    for k,cc in((1,'ma'),(2,'ma100'),(3,'d1'),(4,'d5')): F[K[k]][i]=s*q[cc].values
    P=lambda z:c[np.maximum(np.searchsorted(t,z-900,side='right')-1,0)]
    for k,h in((5,3),(6,24)): F[K[k]][i]=s*(P(g.t0.values)-P(g.t0.values-h*3600))/(q.atr.values*P(g.t0.values))
F['同じ日の取引数']=S.groupby('date').s.transform('size').values.astype(float); F['曜日']=np.array([d.weekday() for d in S.date],float); F['月']=np.array([d.month for d in S.date],float)
# previous result of the same EA
u=S.groupby(['s','date']).pl.sum().reset_index().sort_values(['s','date']); u['prev']=u.groupby('s').pl.shift(1); F['そのEAの前回が負け']=(S.merge(u[['s','date','prev']],on=['s','date'],how='left').prev<0).values.astype(float)
S['u']=S.pl/S.groupby('s').pl.transform(lambda x:x.abs().mean())
A=y<2019; print('全EAまとめ(1件の損益を、そのEAのふだんの大きさで割った値)')
for k,v in F.items():
    if k in('曜日','月','そのEAの前回が負け'): b=v
    else: b=pd.qcut(pd.Series(v),5,labels=False,duplicates='drop').values
    r=pd.DataFrame({'b':b,'u':S.u,'w':S.pl>0,'A':A}); g=r.groupby(['A','b']).agg(u=('u','mean'),w=('w','mean')); print(k,'前半',(g.loc[True].u).round(2).tolist(),'後半',g.loc[False].u.round(2).tolist(),'勝率',(r.groupby('b').w.mean()*100).round().astype(int).tolist())
print('EA別: 前半と後半で同じ向き、両方とも|t|>=1.7'); o=[]; nt=0
for n,g in S.groupby('s'):
    i=g.index.values; dk=g.groupby('date').ngroup().values
    for k,v in F.items():
        if k in('曜日','月'):
            for z in np.unique(v): 
                m=v[i]==z; T=[]
                for h in(True,False):
                    a=g.u.values[m&(A[i]==h)]; b=g.u.values[~m&(A[i]==h)]
                    if len(a)<12 or len(b)<12: T=[];break
                    T.append((a.mean()-b.mean())/(a.var()/len(a)+b.var()/len(b))**.5)
                if T: nt+=1
                if T and T[0]*T[1]>0 and min(map(abs,T))>=1.7: o.append((n,f'{k}={int(z)}',round(T[0],1),round(T[1],1),int(m.sum()),round(g.pl.values[m].sum()/1e4,1)))
        else:
            T=[]
            for h in(True,False):
                m=(A[i]==h)&~np.isnan(v[i]); a=pd.Series(v[i][m]).rank(); b=pd.Series(g.u.values[m]).rank(); 
                if m.sum()<25 or a.std()==0: T=[];break
                c=a.corr(b); T.append(c*((m.sum()-2)/(1-c*c))**.5)
            if T: nt+=1
            if T and T[0]*T[1]>0 and min(map(abs,T))>=1.7:
                md=np.nanmedian(v[i]); hi=v[i]>md; o.append((n,k,round(T[0],1),round(T[1],1),f'高い半分{g.pl.values[hi].sum()/1e4:.1f}万',f'低い半分{g.pl.values[~hi].sum()/1e4:.1f}万'))
print('調べた組み合わせ',nt,'偶然だけで残る見込み',round(nt*2*.045**2,1)); [print('  ',*x) for x in o]

print('G5荒れ具合5等分(万)',[round(x,1) for x in S[S.s=='G5'].assign(b=lambda q:pd.qcut(F[K[0]][q.index],5,labels=False)).groupby('b').pl.sum()/1e4])
print('大負け(各EAの下位5%)の特徴: 荒れ具合の中央',round(np.nanmedian(F[K[0]][S.groupby('s').pl.rank(pct=True).values<=.05]),2),'ふだん',round(np.nanmedian(F[K[0]]),2),'大勝ち上位5%',round(np.nanmedian(F[K[0]][S.groupby('s').pl.rank(pct=True).values>.95]),2))
