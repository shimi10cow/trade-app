import numpy as np,pandas as pd
U=pd.read_pickle('ub_user.pkl');M=pd.read_pickle('ub_new.pkl'); yr=9.34
M['sl']=np.where(M.s=='B',40,150)*M.ypp/1e6; f=M.pair!='NASDAQ100'
print('作者ロットで損切りに当たった時の損失%'); print((M[f].groupby('s').sl.median()*100).round(1).to_dict())
h=f&(M.s!='B')&(M.mae+M.cost>=150); print('期間中の損切り',int(h.sum()),(M[h].p*100).round(1).tolist(),M[h].s.tolist())
ls=M[M.p<0].p*100; print('ふだんの負け 中央',round(ls.median(),2),'95%点',round(ls.quantile(.05),2)); print('B以外5%超の負け',int((M.p<-.05).sum()),'3%超',int((M.p<-.03).sum()),'最大',round(M.p.min()*100,1))
q=np.where(f,M.p/M.sl*.01,M.p); 
def dd(p): e=np.cumsum(p); return (np.maximum.accumulate(np.maximum(e,0))-e).max()
o=np.argsort(M.et.values); print('損切り=1%にそろえた場合 年%',round(q.sum()/yr*100,1),'DD',round(dd(q[o])*100,1))
B=U[(U.sym=='BTCUSD')&(U.t<'2019-06-27')&(U.exit_t>='2019-06-25')]; print(B[['key','side','t','exit_t','entry','exit','R']].to_string())
