import pandas as pd,numpy as np
S=pd.read_pickle('mae.pkl').reset_index(drop=True); S['y']=[d.year for d in S.date]; X=S.pair=='NASDAQ100'; S['net0']=S.net
def sim(sl,slip=0.,nas=None):
    z=S.net.copy(); m=(~X)&(S.s!='B')&(S.mae+S.cost>=sl); z[m]=-(sl+slip*sl) ; 
    if nas: k=X&(S.mae>=nas); z[k]=-(nas*100*(1+slip))-S.cost[k]
    return z*S.ypp/1e4,m
def dd(v): e=v.groupby(S.date).sum().cumsum(); return (e.cummax().clip(lower=0)-e).max()
for sl in(20,30,40,50,60,80,100,120,150,200,250,300,9e9):
    v,m=sim(sl); w,_=sim(sl,.1); print(f'損切り{sl:>6.0f} 当たる{m.sum():5d}件({m[~X].mean()*100:4.1f}%) 合計{v.sum():6.0f}万 すべり1割{w.sum():6.0f} DD{dd(v):5.1f} 最悪日{v.groupby(S.date).sum().min():6.1f} | 11-18 {v[S.y<2019].sum():5.0f} 19-26 {v[S.y>=2019].sum():5.0f}')
print('NASDAQ %'); 
for n in(1,1.5,2,3,4,5,99): v,_=sim(9e9,.0,n); q=v[X]; e=q.groupby(S.date[X]).sum().cumsum(); print(n,'当たる',(S.mae[X]>=n).sum(),round(q.sum(),1),'DD',round((e.cummax().clip(lower=0)-e).max(),1),'11-18',round(q[S.y<2019].sum(),1),'19-',round(q[S.y>=2019].sum(),1))
rows=[]
for n,g in S[(~X)&(S.s!='B')].groupby('s'):
    r={'記号':n}
    for sl in(30,50,70,100,150,200,9e9):
        v=np.where(g.mae+g.cost>=sl,-sl*1.05,g.net)*g.ypp/1e4; e=pd.Series(v,g.index).groupby(g.date).sum().cumsum(); r['なし' if sl>1e6 else str(sl)]=f'{v.sum():.0f}/{(e.cummax().clip(lower=0)-e).max():.0f}'
    G=[20,30,40,50,60,80,100,120,150,200,300,9e9]; f=lambda q,sl:(np.where(q.mae+q.cost>=sl,-sl*1.05,q.net)*q.ypp).sum()/1e4; a,b=g[g.y<2019],g[g.y>=2019]; best=max(G,key=lambda k:f(a,k)); r['前半の最良']='なし' if best>1e6 else best; r['後半 その幅']=round(f(b,best),1); r['後半 なし']=round(f(b,9e9),1); r['後半100']=round(f(b,100),1); rows.append(r)
print('合計/DD(万) すべり5%'); print(pd.DataFrame(rows).to_string(index=False))
