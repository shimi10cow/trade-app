import io,contextlib
src=open('cmpa.py').read(); i=src.index("fz=lambda t"); j=src.index("Z=pd.concat(Q)")
with contextlib.redirect_stdout(io.StringIO()): exec(src[:i])
n0=len(Q)
ds=[d for d in W if d<=C[-1]]; c16=pd.Series(px('NAS100USD',ds,NYT,960),pd.Index(ds)).dropna(); c16=c16[[d not in us for d in c16.index]]
def lg(s): k=np.array(s.index); return {d:(s.values[np.searchsorted(k,d)-1] if np.searchsorted(k,d)>0 else np.nan) for d in C}
lo=lg((c16<=c16.rolling(20).min()).astype(float)); hi=lg((c16>=c16.rolling(20).max()).astype(float)); m5=lg(c16.pct_change(5)*100)
ye={d for d in C if d.month==12 and d.day>=15}; ex_=T(-3)|ye; new={d for d in C if lo[d]==1}-ex_; old={d for d in C if z20.get(d,0)<=-1.5 and nr.get(d,0)<0}-ex_
Q.clear()
for nm,S in(('F③旧',old),('F③新',new)):
    for p,l in(('EURUSD',.28),('GBPUSD',.24),('AUDUSD',.23)): R1(nm,p,-1,S,LD,900,960,2.,l)
R1('L新','GBPJPY',1,{d for d in C if d.day>=25 and hi[d]==1},LD,540,1020,3.4,.123); 
for p,l in(('GBPUSD',.05),('AUDUSD',.09)): R1('N新',p,-1,{d for d in C if m5[d]<=-5.1},LD,900,960,2.,l)
Z=pd.concat(Q); Z['y']=[d.year for d in Z.d]; Z.to_pickle('w25/lr_new.pkl')
for n,g in Z[Z.y<2025].groupby('rule'): dd=g.groupby('d').r.sum(); print(n,'年間日数',round(len(dd)/13,1),'PF',round(g.r[g.r>0].sum()/-g.r[g.r<0].sum(),2),'t',round(dd.mean()/dd.std()*len(dd)**.5,2),'年%',round(g.r.sum()/13,1),'2025-26平均pips',round(Z[(Z.rule==n)&(Z.y>=2025)].x.mean(),1),'12-24',round(g.x.mean(),1))
O=pd.read_pickle('w25/longrun.pkl'); a=pd.Series([34,103,42,85,117,56,51,69,120,31,184,84,66],range(2012,2025)); P=lambda z:z.groupby('y').r.sum().reindex(range(2012,2025)).fillna(0)
b0=P(O); b1=b0-P(O[O.rule.isin(['F③株安','N'])])+P(Z[Z.rule.isin(['F③新','N新','L新'])])
for n,b in(('前',b0),('後',b1)): print(n,'相関',round(np.corrcoef(b,a)[0,1],3),'平均',round(b.mean(),1),'平均ずれ',round((b-a).abs().mean(),1),b.round(0).astype(int).to_dict())
