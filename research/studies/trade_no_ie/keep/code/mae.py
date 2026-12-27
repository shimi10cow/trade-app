import io,contextlib,sys
sys.argv=['x']; src=open('long.py').read()
a="rows.append((d,p,s,n,g,sp_/px_now*1e4,u,True,sp_/u*1e4))"; assert a in src
src=src.replace("for (d,_,s),u,v in zip(ev,e,x_): ","for (d,_,s),u,v,tA,tB in zip(ev,e,x_,ts(ds,'NY',-420),ts(ds,'NY',1095)): TM.append((tA,tB)); ")
b="rows.append((d,p,s,n,g,co,u[j],xm,co))"; assert b in src; src=src.replace(b,b+"; TM.append((t0[j],t1[j]))")
c="S['R']"; k="R['S'].add((ds[j],p,b_ if s>0 else s_));"; assert k in src; src=src.replace(k,k+" TM.append((t0[j],t1[j]));")
src=src.replace("rows=[]; cost_tab","TM=[]; rows=[]; cost_tab").replace("S.to_pickle(","(lambda *_:0)(").replace("pickle.dump((dict(R)","(lambda *_:0)((dict(R)")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
assert len(TM)==len(S); S['t0'],S['t1']=zip(*TM)

RT={p:(RAW[p].index.as_unit('s').asi8,RAW[p].high.values,RAW[p].low.values) for p in RAW}; o=[]
for r in S.itertuples():
    t,h,l=RT[r.pair]; i,j=np.searchsorted(t,[r.t0,r.t1]); 
    if j<=i: o.append(np.nan); continue
    a=(r.entry-l[i:j].min()) if r.dir==b_ else (h[i:j].max()-r.entry); a=max(a,0); a=a/r.entry*100 if r.pair==NQ else a*mult(r.pair); o.append(min(a,40) if r.s=='B' else a)
S['mae']=o; S['k']=[r.s+('NAS' if r.pair==NQ else '') for r in S.itertuples()]; S.loc[S.pair==NQ,'net']/=100
g=S.groupby('k'); R=pd.DataFrame({'avg':g.net.mean(),'win':g.net.apply(lambda x:x[x>0].mean()),'loss':g.net.apply(lambda x:x[x<=0].mean()),'worst':g.net.min(),'med':g.mae.median(),'p90':g.mae.quantile(.9),'max':g.mae.max(),'nan':g.mae.apply(lambda x:x.isna().sum())}); print(R.round(2).to_string())
b=S[S.s=='B']; print('B SL率',(b.mae>=39.9).mean()); w=S.loc[S[S.pair!=NQ].groupby('k').mae.idxmax()][['k','date','pair','mae','net']]; print(w.to_string())
