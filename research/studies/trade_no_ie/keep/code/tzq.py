import pandas as pd,glob,sys,numpy as np
from xq0 import L
n=sys.argv[1]; o=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"oa5/{'NAS100USD' if n=='US100' else n}_*"))]).drop_duplicates('time').sort_values('time'); o=pd.Series(o.open.values,pd.to_datetime(o.time.values,unit='s'))
x=L(n,'M15').open['2011':'2024']; k=x.index.year*100+x.index.isocalendar().week.values.astype(int); R={}
for h in(1,2,3,4):
    y=o.reindex(x.index-pd.Timedelta(hours=h)); d=pd.DataFrame({'a':np.log(x.values/np.roll(x.values,1)),'b':np.log(y.values/np.roll(y.values,1)),'w':x.index.to_period('W')}).iloc[1:].dropna(); d=d[(d.a.abs()<.02)&(d.b.abs()<.02)]; R[h]=d.groupby('w').apply(lambda g:g.a.corr(g.b) if len(g)>200 else np.nan)
R=pd.DataFrame(R).dropna(how='all'); b=R.idxmax(axis=1); m=R.max(axis=1); s=[]; p=None
for w,v in b.items():
    if v!=p: s.append(f'{w.start_time.date()}:+{v}'); p=v
print(n,'週',len(R),'最大相関 中央',round(m.median(),3),'最低',round(m.min(),3)); print('  ',' '.join(s))
