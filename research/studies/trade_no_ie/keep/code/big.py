import io,contextlib,sys
sys.argv=['x']; src=open('long.py').read()
a="rows.append((d,p,s,n,g,sp_/px_now*1e4,u,True,sp_/u*1e4))"; assert a in src
src=src.replace("for (d,_,s),u,v in zip(ev,e,x_): ","for (d,_,s),u,v,tA,tB in zip(ev,e,x_,ts(ds,'NY',-420),ts(ds,'NY',1095)): TM.append((tA,tB)); ")
b="rows.append((d,p,s,n,g,co,u[j],xm,co))"; assert b in src; src=src.replace(b,b+"; TM.append((t0[j],t1[j]))")
c="S['R']"; k="R['S'].add((ds[j],p,b_ if s>0 else s_));"; assert k in src; src=src.replace(k,k+" TM.append((t0[j],t1[j]));")
src=src.replace("rows=[]; cost_tab","TM=[]; rows=[]; cost_tab").replace("S.to_pickle(","(lambda *_:0)(").replace("pickle.dump((dict(R)","(lambda *_:0)((dict(R)")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
assert len(TM)==len(S); S['t0'],S['t1']=zip(*TM)

RT={p:(RAW[p].index.as_unit('s').asi8,RAW[p].high.values,RAW[p].low.values) for p in RAW}; o=[]; wt=[]
for r in S.itertuples():
    t,h,l=RT[r.pair]; i,j=np.searchsorted(t,[r.t0,r.t1]); 
    if j<=i: o.append(np.nan); continue
    wt.append(t[i+(l[i:j].argmin() if r.dir==b_ else h[i:j].argmax())]); a=(r.entry-l[i:j].min()) if r.dir==b_ else (h[i:j].max()-r.entry); a=max(a,0); a=a/r.entry*100 if r.pair==NQ else a*mult(r.pair); o.append(min(a,40) if r.s=='B' else a)
S['mae']=o; 
S['wt']=wt; J=lambda x:pd.Timestamp(int(x),unit='s',tz='UTC').tz_convert('Asia/Tokyo').strftime('%m/%d %H:%M')
q=S[(S.pair!=NQ)&(S.mae>=150)].sort_values('mae',ascending=False); print('150pips以上',len(q),'/',(S.pair!=NQ).sum(),'200以上',(q.mae>=200).sum(),'300以上',(q.mae>=300).sum())
for r in q.head(32).itertuples(): print(r.date,r.s,r.pair,r.dir,round(r.mae),'最終',round(r.net),'入',J(r.t0),'底',J(r.wt),'出',J(r.t1),'入値',r.entry)
def path(p,a,b,f='30min'):
    d=RAW[p][['open','high','low','close']]; x=d[(d.index>=pd.Timestamp(a,tz='Asia/Tokyo'))&(d.index<pd.Timestamp(b,tz='Asia/Tokyo'))]; x=x.tz_convert('Asia/Tokyo').resample(f).agg(dict(open='first',high='max',low='min',close='last')).dropna(); print(p); print(' '.join(f"{i.strftime('%H:%M')}:{r.high:.5g}/{r.low:.5g}" for i,r in x.iterrows()))
path(EJ,'2011-03-17 00:00','2011-03-17 13:00'); path(UJ,'2015-08-24 08:00','2015-08-25 05:00','60min'); path(EA,'2016-03-10 18:00','2016-03-11 05:00'); path(UJ,'2024-05-02 03:30','2024-05-02 09:50'); path(Au,'2011-11-30 19:00','2011-12-01 01:00')
o=pd.read_parquet('oa5/EURJPY_2011_03.parquet'); o.index=pd.to_datetime(o.time,unit='s',utc=True); y=o['2011-03-16 20:30':'2011-03-16 22:30']; print('OANDA EURJPY 最安',y.low.min(),y.low.idxmin())
