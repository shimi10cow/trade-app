import pandas as pd,pickle,datetime as dt,numpy as np
S=pd.read_pickle('long_tr.pkl'); x=pd.read_csv('xmw2/w25/sim.csv'); x['date']=pd.to_datetime(x.date).dt.date; a=S[(S.date>=dt.date(2025,1,1))&(S.date<=dt.date(2026,12,24))]
f=lambda d:{(r.date,r.pair,r.dir,r.s) for r in d.itertuples()}; p,q=f(a),f(x); print('長期版',len(p),'これまでの再現',len(q),'共通',len(p&q))
for t,z in(('長期版だけ',p-q),('前回だけ',q-p)): print(t,sorted((k[3],str(k[0]),k[1]) for k in z))
A=pd.read_pickle('xmw2/w25/final.pkl'); A=A[A.pips.notna()] if 'pips' in A else A; m=a.merge(A[['date','pair','dir','strategy','pl','day_start_balance']+(['pips'] if 'pips' in A else [])].rename(columns={'strategy':'s','pl':'apl'}),on=['date','pair','dir','s']); print('実際と一致',len(m)); 
if 'pips' in m: e=(m.net-m.pips); print('値幅の差 中央',round(e.median(),2),'絶対値の中央',round((e-e.median()).abs().median(),2)); print(m.assign(e=e).groupby('s').e.agg(['median','size']).round(2).T.to_string())
