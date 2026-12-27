# merged long history: XM with per-week clock offset measured against OANDA; OANDA 5-min fills coarse/mismatched weeks. UTC. No strategy is run.
import pandas as pd,glob,sys,numpy as np
from xq0 import L
n=sys.argv[1]; c4=['open','high','low','close']
o=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"oa5/{'NAS100USD' if n=='US100' else n}_*"))]).drop_duplicates('time').sort_values('time'); o.index=pd.to_datetime(o.time.values,unit='s'); o=o[c4]
q=L(n,'M15'); H=pd.Timedelta(hours=1); wk=lambda i:(i-pd.to_timedelta(i.dayofweek,unit='D')).normalize()
x=q.open[:'2024-12-28']; R={}
for h in(1,2,3):
    y=o.open.reindex(x.index-h*H); d=pd.DataFrame({'a':np.log(x.values/np.roll(x.values,1)),'b':np.log(y.values/np.roll(y.values,1)),'w':wk(x.index)}).iloc[1:].dropna(); d=d[(d.a.abs()<.02)&(d.b.abs()<.02)]; g=d.groupby('w'); cnt=g.size(); R[h]=g.apply(lambda t:t.a.corr(t.b),include_groups=False).where(cnt>250)
R=pd.DataFrame(R); b=R.max(axis=1); off=R.dropna(how='all').idxmax(axis=1); ok=off[b.reindex(off.index)>.95]
late=pd.date_range('2024-12-23','2026-12-21',freq='W-MON'); ok=pd.concat([ok[ok.index<late[0]],pd.Series([int(pd.Timestamp(w+pd.Timedelta(days=2)).tz_localize('Europe/Helsinki').utcoffset().total_seconds()/3600) for w in late],late)])
s=L(n,'M1') if n=='USDJPY' else q; w=wk(s.index); h=ok.reindex(w).values; cw=pd.Series(1,w).groupby(level=0).size(); full=5000 if n=='USDJPY' else 330
use=~np.isnan(h.astype(float))&(cw.reindex(w).values>=full*.6); a=s[use].copy(); a.index=a.index-pd.to_timedelta(h[use].astype(float),unit='h'); a=a[c4+['spread']].assign(src='XM')
g_=pd.Series(1,wk(a.index+3*H)).groupby(level=0).size(); gw=set(g_[g_>=full*.5].index)
f=o[[t not in gw for t in wk(o.index+3*H)]].assign(spread=np.nan,src='OANDA'); d=pd.concat([a,f]).sort_index(); d=d[~d.index.duplicated()]; d.loc[d.spread==0,'spread']=np.nan; d.index=d.index.tz_localize('UTC'); d.to_parquet(f'lx/{n}.parquet')
z_=pd.Series(d.index.tz_localize(None)); e_=z_.diff(); e_=e_[(e_>pd.Timedelta(hours=6))&(z_.dt.dayofweek.between(1,4))]; print('GAP',n,len(e_),[(str(z_[i-1])[:16],str(z_[i])[:16]) for i in e_.index if not(z_[i].month==12 and z_[i].day>=24 or z_[i].month==1 and z_[i].day<=3)][:12])
j=pd.concat([d[(d.src=='XM')].open.tz_localize(None),o.open],axis=1,join='inner'); j.columns=['x','o']; j=j[j.index.minute%15==0]; pip=1 if n=='US100' else .01 if n.endswith('JPY') else .0001; r=((j.x-j.o)/pip).abs()
yr=d.groupby([d.index.year,'src']).size().unstack(fill_value=0); wd=set(d.index.tz_convert('America/New_York').date); ms=[str(t.date()) for t in pd.bdate_range('2011-01-10','2026-12-23') if t.date() not in wd and (t.month,t.day) not in((12,25),(1,1))]
fw=sorted(set(wk(f.index+3*H))); print(n,'|XM週',len(gw),'OANDA週',len(fw),'最後',str(fw[-1])[:10] if fw else '-','|2015以降のOANDA週',[str(t)[:10] for t in fw if t.year>=2015 and t.year!=2018][:6],'|価格差 中央',round(r.median(),2),'95%',round(r.quantile(.95),2),'99%',round(r.quantile(.99),2),'|欠けた平日',len(ms),ms[:8],'|スプレッドあり',str(d.spread.first_valid_index())[:10])
