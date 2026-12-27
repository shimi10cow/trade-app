import pandas as pd, numpy as np, sys
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import areas, server_to_jst_min
X=pd.read_pickle('dv2_trades.pkl'); H=(X.half=='前03-14').values; y=X.差10.values
X['期']=pd.cut(X.te.dt.year,[2002,2007,2012,2018,2027],labels=['03-07','08-12','13-18','19-26'])
rules={'全候補':np.ones(len(X),bool),
 '推進TL生':X.pTL.isin(['alive','touch']).values,
 'レンジ無':~X.range.values,
 'A 推進TL生・レンジ無':(X.pTL.isin(['alive','touch'])&~X.range).values,
 'B A＋週足順':(X.pTL.isin(['alive','touch'])&~X.range&(X.w1=='same')).values,
 'C A＋5波まで':(X.pTL.isin(['alive','touch'])&~X.range&(X.bo<=1)).values}
# null for rule A: random subsets of same size per half
rng=np.random.default_rng(1)
M=rules['A 推進TL生・レンジ無']
upl=lambda M:(y[M&H].mean()-y[H].mean(), y[M&~H].mean()-y[~H].mean())
obs=min(upl(M)); nul=[]
for _ in range(2000):
    R=np.zeros(len(X),bool)
    R[rng.choice(np.where(H)[0],(M&H).sum(),replace=False)]=True; R[rng.choice(np.where(~H)[0],(M&~H).sum(),replace=False)]=True
    nul.append(min(upl(R)))
print('A uplift (min of halves)',round(obs,2),' random-subset p =',np.mean(np.array(nul)>=obs))
AR=areas('EURUSD'); J=lambda d:int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(d)]))[0])
tj=server_to_jst_min(pd.DatetimeIndex(X.te))
def area(M,w0,w1):
    A=[a for a in AR if w0<=a['a']<=w1]; W=(tj>=w0)&(tj<=w1)&M
    ok=[any(a['s']==s and a['a']-2880<=t<=a['b'] for a in A) for t,s in zip(tj[W],X.s.values[W])]
    caught=sum(any(a['s']==s and a['a']-2880<=t<=a['b'] for t,s in zip(tj[W],X.s.values[W])) for a in A)
    return f"{round(np.mean(ok)*100) if len(ok) else '-'}% n{W.sum()} 拾{caught}/{len(A)}"
yrs=23.4
for k,M in rules.items():
    Z=X[M]; e=Z.groupby('期',observed=False).差10.mean().round(2).to_dict()
    print(f"{k:14s} 年{len(Z)/yrs:4.1f} 差10 前{y[M&H].mean():+.2f} 後{y[M&~H].mean():+.2f} 伸び中{Z.mfe10.median():.2f} 逆行中{Z.mae10.median():.2f} 先2ATR{Z.先2ATR.mean():.2f} 期{e} 新{area(M,J('2021-12-01'),J('2026-12-31'))} 旧{area(M,J('2016-01-01'),J('2017-12-31'))}")
