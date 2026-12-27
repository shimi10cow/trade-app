import numpy as np,pandas as pd
U=pd.read_pickle('ub_user.pkl');M=pd.read_pickle('ub_new.pkl')
g=U.groupby('sym')[['swapR','costR']].sum().round(1); print('スワップR',g[g.abs().sum(axis=1)>0].to_dict('index'))
Z=np.load('ub_paths.npz'); u,w=Z['u']*.01,Z['w']   # own 1%, author lot 1.0
G=pd.date_range('2017-07-01',periods=len(u),freq='h'); e=G<pd.Timestamp('2026-11-01'); u,w,G=u[e],w[e],G[e]
D=pd.DataFrame(dict(u=u,w=w),G).resample('D').sum(); D=D[D.index.dayofweek<7]; yr=9.34
print('年平均% 自分1%',round(D.u.sum()/yr*100),'新1.0',round(D.w.sum()/yr*100),'日の標準偏差%',(D.std()*100).round(2).to_dict())
for h,m in(('前半',D.index.year<2022),('後半',D.index.year>=2022),('全体',D.index.year>0)):
    x=D[m]; r=(x.w.mean()/x.w.var())/(x.u.mean()/x.u.var()); wk=x.resample('W').sum(); r2=np.linalg.solve(wk.cov(),wk.mean()); print(h,'理論の比(新ロット/自分1%) 日',round(r,2),'週',round(r2[1]/r2[0],2),'同じ揺れの比',round(x.u.std()/x.w.std(),2))
def dd(p):
    s=np.cumprod(1+p); return (1-s/np.maximum.accumulate(np.maximum(s,1))).max()
def dds(p): s=np.cumsum(p); return (np.maximum.accumulate(np.maximum(s,0))-s).max()
H1=G.year<2022; print('比率ごと 自分1%固定: ロット,年単利%,含みDD%(単利),効率,前半効率,後半効率,複利DD,最悪日')
def row(a,b):
    p=a*u+b*w; q=[p[H1],p[~H1]]; d=pd.Series(p,G).resample('D').sum().min(); return [round(p.sum()/yr*100),round(dds(p)*100,1),round(p.sum()/yr/dds(p),1)]+[round(x.sum()/(len(x)/8766)/dds(x),1) for x in q]+[round(dd(p)*100,1),round(d*100,1)]
for b in(0,.25,.5,.75,1,1.25,1.5,2): print(b,row(1,b))
print('自分なし',row(0,1))
# block bootstrap (13 weeks) with edge cut
W=D.resample('W').sum().values; rng=np.random.default_rng(1); n=52*3; L=13; N=3000; st=rng.integers(0,len(W)-L,(N,n//L)); ix=(st[:,:,None]+np.arange(L)).reshape(N,-1); mu=W.mean(0)
print('3年シミュ: 自分%,新ロット,エッジ残り -> 年利中央, DD中央, DD悪い5%, DD30%超の確率')
for a,b in((1,0),(1,.5),(1,.75),(1,1),(.75,.75),(.75,1),(.5,.5),(.5,1)):
    o=[]
    for ku,kw in((1,1),(.5,.5),(.7,.3)):
        X=W[ix]-mu*(1-np.array([ku,kw])); p=np.maximum(X@np.array([a,b]),-.95); s=np.cumprod(1+p,1); m=(1-s/np.maximum(np.maximum.accumulate(s,1),1)).max(1); o.append((round((np.median(s[:,-1])**(1/3)-1)*100),round(np.median(m)*100),round(np.quantile(m,.95)*100),round((m>.3).mean()*100)))
    print(a,b,o)
d=pd.Series(u,G).resample('D').sum().nsmallest(4); print('自分の最悪日',(d*100).round(1).to_dict())
t=pd.Timestamp('2019-06-27'); x=U[(U.t<t+pd.Timedelta('1D'))&(U.exit_t>=t)]; print(x[['key','side','t','exit_t','R']].to_string())
# simultaneous open risk
print('BTCの合計R',round(U[U.sym=='BTCUSD'].R.sum(),0),'全体',round(U.R.sum()))
