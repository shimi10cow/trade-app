import pandas as pd, numpy as np, pickle
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
CT=pd.read_pickle('EURUSD_ctl.pkl')
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
H1=m.resample('1h').agg(agg).dropna(); H1c=(H1.index+pd.Timedelta(hours=1)).values
tr=np.maximum(H1.h-H1.l,np.maximum(abs(H1.h-H1.c.shift()),abs(H1.l-H1.c.shift()))); A1=tr.rolling(14).mean().values
T15c=(m.index+pd.Timedelta(minutes=15)).values; n=len(m)
H4=m.resample('4h').agg(agg).dropna(); H4c=(H4.index+pd.Timedelta(hours=4)).values
tr4=np.maximum(H4.h-H4.l,np.maximum(abs(H4.h-H4.c.shift()),abs(H4.l-H4.c.shift()))); A4=tr4.rolling(14).mean().values
maj4=pickle.load(open('dv1_dow.pkl','rb'))['H4']['maj']
rows=[]
for r in CT[CT.tf=='M15'].itertuples():
    i=np.searchsorted(T15c,r.te.to_datetime64())
    if i<500 or i>=n-961: continue
    s=r.s; j4=np.searchsorted(H4c,T15c[i],side='right')-1; j1=np.searchsorted(H1c,T15c[i],side='right')-1
    Hs=m.h.values if s>0 else -m.l.values; Ls=m.l.values if s>0 else -m.h.values; en=s*m.c.values[i]
    lo=Ls[i-r.n_corr:i+1].argmin()+i-r.n_corr; low=Ls[lo]
    w=slice(i+1,i+961); a4=A4[j4]
    up2=np.argmax(Hs[w]>=en+2*a4) if (Hs[w]>=en+2*a4).any() else 10**9; dn1=np.argmax(Ls[w]<=en-a4) if (Ls[w]<=en-a4).any() else 10**9
    rows.append(dict(te=r.te,s=s,h4=maj4[j4]==s,ncorr=r.n_corr,spd=(Hs[max(0,lo-32):lo+1].max()-low)/A1[j1],差=(Hs[w].max()-en)/a4-(en-Ls[w].min())/a4,先2=up2<dn1))
Y=pd.DataFrame(rows); Y['half']=np.where(Y.te.dt.year<=2014,'前','後'); Y=Y[Y.h4]
Y['長さ']=pd.cut(Y.ncorr,[0,24,48,96,1e9],labels=['~6h','6-12h','12-24h','24h+']); Y['速さ']=pd.qcut(Y.spd,3,labels=['遅','中','速'])
print('H4 trend-side M15 CTL breaks',len(Y), '全体', Y.groupby('half')[['差','先2']].mean().round(2).to_dict())
for c in ('長さ','速さ'): print(Y.groupby([c,'half'],observed=False)[['差','先2']].mean().unstack().round(2).to_string(), Y[c].value_counts().to_dict())
Z=Y[(Y.ncorr>=48)&(Y.速さ=='速')]; print('両方', Z.groupby('half')[['差','先2']].agg(['size','mean']).round(2).to_string())
