import pandas as pd,numpy as np,glob,sys
sys.path.insert(0,'/home/user/trade-app'); sys.dont_write_bytecode=True
from mt5_ea.live.report import costs_swaps
A,B=pd.Timestamp('2017-07-01'),pd.Timestamp('2026-11-01'); YR=(B-A).days/365.25
U=pd.concat([pd.read_pickle(f) for f in glob.glob('ubt/*_full.pkl')],ignore_index=True); print('銘柄',U.sym.nunique(),'EA',U.key.nunique(),'全件',len(U),'決済前',U.R.isna().sum())
U=U[U.R.notna()&U.exit_t.notna()].reset_index(drop=True)
def st(p,n=''):
    w=p[p>0].sum(); l=-p[p<0].sum(); return f'{n} {len(p)}回 勝率{(p>0).mean()*100:.1f}% PF{w/l:.2f} 合計{p.sum():.1f}'
def dda(p): e=np.cumsum(p); return (np.maximum.accumulate(np.maximum(e,0))-e).max()
o=U.sort_values('exit_t'); print('アプリと同じ形(R):',st(o.R),'年',round(o.R.sum()/YR,1),'DD',round(dda(o.R.values),1),'  アプリの表示: 3557回 44.5% PF2.01 年+199R DD24.9R')
U=costs_swaps(U); o=U.sort_values('exit_t'); print('スワップ等込み:',st(o.R),'年',round(o.R.sum()/YR,1),'DD',round(dda(o.R.values),1))
U['et']=U.exit_t
# new 24 EAs: author lots per 1M yen, SL150 (B keeps own 40), exits in server time
M=pd.read_pickle('mae.pkl'); fx=M.pair!='NASDAQ100'; hit=fx&(M.s!='B')&(M.mae+M.cost>=150); M['p']=np.where(hit,-150*1.05*M.ypp,M.pl)/1e6
M['t']=pd.to_datetime(M.t0,unit='s',utc=True).dt.tz_convert('Europe/Athens').dt.tz_localize(None); M['et']=pd.to_datetime(M.t1,unit='s',utc=True).dt.tz_convert('Europe/Athens').dt.tz_localize(None)
print('新 全期間 SL150',round(M.p.sum()*100),'万 損切り',int(hit.sum()))
M=M[(M.t>=A)&(M.t<B)]
U.to_pickle('ub_user.pkl'); M.to_pickle('ub_new.pkl')
def sim(rk,lot,half=True):
    X=[];
    if rk: X.append(pd.DataFrame(dict(et=U.et,f=U.R*rk,u=1)))
    if lot: X.append(pd.DataFrame(dict(et=M.et,f=M.p*lot,u=0)))
    X=pd.concat(X).sort_values('et',kind='stable'); eq=pk=1.;mdd=0;E=[];P=[]
    for f,u in zip(X.f.values,X.u.values):
        g=f*(.5 if half and u and eq<.9*pk else 1.); P.append(g); eq*=1+g; pk=max(pk,eq); mdd=min(mdd,eq/pk-1); E.append(eq)
    P=np.array(P); X['g']=P; y=X.groupby(X.et.dt.year).g.apply(lambda v:np.prod(1+v)-1); mo=X.groupby(X.et.dt.to_period('M')).g.sum()
    fl=X.f.values
    return dict(回=len(X),年回=round(len(X)/YR),勝率=round((fl>0).mean()*100,1),PF=round(fl[fl>0].sum()/-fl[fl<0].sum(),2),年利=round((eq**(1/YR)-1)*100),DD=round(mdd*100,1),単利年=round(fl.sum()/YR*100),単利DD=round(dda(fl)*100,1),負け月=f'{(mo<0).sum()}/{len(mo)}',最悪月=round(mo.min()*100,1),最悪年=f'{y.idxmin()} {y.min()*100:.0f}%')
T={}
for rk in(.005,.01):
    T[f'自分 {rk*100}%']=sim(rk,0); 
    for lot in(.5,): T[f'合算 {rk*100}%+半分']=sim(rk,lot)
T['新 作者の半分']=sim(0,.5); T['新 作者ロット']=sim(0,1)
pd.set_option('display.width',250); print(pd.DataFrame(T).T.to_string())
a=U.groupby(U.et.dt.to_period('M')).R.sum(); b=M.groupby(M.et.dt.to_period('M')).p.sum(); ix=pd.period_range('2017-07','2026-10',freq='M'); a=a.reindex(ix,fill_value=0); b=b.reindex(ix,fill_value=0)
print('月の相関',round(a.corr(b),2),'自分が負けた月',int((a<0).sum()),'そのうち新がプラス',int(((a<0)&(b>0)).sum()),'両方負け',int(((a<0)&(b<0)).sum()))
