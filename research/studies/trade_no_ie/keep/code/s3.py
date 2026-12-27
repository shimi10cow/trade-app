from s1 import *
from sklearn.metrics import roc_auc_score
t0,t1,th=15,23,.9; rows=[]
for p in PR:
    at=tr(p).rolling(14).mean().shift(1).reindex(days).values*mult(p); c=DY[p].c; r=c.pct_change(); G=lambda s:s.shift(1).reindex(days).values
    sd=r.rolling(20).std(); f={f'tr{k}':G(c/c.shift(k)-1)/G(sd) for k in(1,2,3,5,10,20,50)}; f['z20']=G((c-c.rolling(20).mean())/c.rolling(20).std()); f['rg']=G(tr(p)/tr(p).rolling(14).mean()); f['atrpct']=G(tr(p).rolling(14).mean()/c)
    f['atrratio']=G(tr(p).rolling(14).mean()/tr(p).rolling(50).mean())
    for i,d in enumerate(days):
        for h in range(t0,t1+1):
            a=h+8; m=(V[p][i,a]-V[p][i,a-3])/at[i]
            if abs(m)>=th:
                s=1 if m>0 else -1; o=dict(d=d,p=p,s='buy' if s>0 else 'sell',h=h,m=abs(m)); v=V[p][i]
                for k in(1,2,6,12): o[f'mv{k}']=s*(v[a]-v[a-k])/at[i] if a>=k else np.nan
                o['dayopen']=s*(v[a]-v[1+8-2])/at[i]
                for k,x in f.items(): o[k]=x[i]*(s if k[:2]=='tr' or k=='z20' else 1)
                rows.append(o); break
F=pd.DataFrame(rows); F['y']=[(a,b,c) in act for a,b,c in zip(F.d,F.p,F.s)]; F['npair']=F.groupby('d').p.transform('size'); F['wd']=[d.weekday() for d in F.d]; F['yr']=[d.year for d in F.d]; F['nas']=[abs(DY['NASDAQ100'].c.pct_change().shift(1).get(d,0)) for d in F.d]
F['anyT']=F.d.isin({x[0] for x in act})
print(F.groupby('p').y.agg(['sum','size']).T.to_string()); print(F.groupby('h').y.agg(['sum','size']).T.to_string()); print(F.groupby('wd').y.agg(['sum','size']).T.to_string()); print(F.groupby('npair').y.agg(['sum','size']).T.to_string())
R=[]
for k in F.columns:
    if k in('d','p','s','y','anyT'): continue
    x=F[k]; o=x.notna(); a=roc_auc_score(F.y[o],x[o]); R.append((round(max(a,1-a),3),k,'high' if a>.5 else 'low',round(x[F.y].median(),2),round(x[~F.y].median(),2),round(x[F.y].min(),2),round(x[F.y].max(),2)))
R.sort(reverse=True); print(*R[:14],sep='\n')
print('FP on days with other S trades',(~F.y&F.anyT).sum(),'FP other days',(~F.y&~F.anyT).sum()); print('month dist traded/rule',[(m,int(g.y.sum()),len(g)) for m,g in F.groupby([d.strftime('%y%m') for d in F.d])]); F.to_pickle('w25/F.pkl')
