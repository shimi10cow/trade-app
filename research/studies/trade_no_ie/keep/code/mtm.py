import io,contextlib,sys
sys.argv=['x']; src=open('long.py').read()
a="rows.append((d,p,s,n,g,sp_/px_now*1e4,u,True,sp_/u*1e4))"; assert a in src
src=src.replace("for (d,_,s),u,v in zip(ev,e,x_): ","for (d,_,s),u,v,tA,tB in zip(ev,e,x_,ts(ds,'NY',-420),ts(ds,'NY',1095)): TM.append((tA,tB)); ")
b="rows.append((d,p,s,n,g,co,u[j],xm,co))"; assert b in src; src=src.replace(b,b+"; TM.append((t0[j],t1[j]))")
c="S['R']"; k="R['S'].add((ds[j],p,b_ if s>0 else s_));"; assert k in src; src=src.replace(k,k+" TM.append((t0[j],t1[j]));")
src=src.replace("rows=[]; cost_tab","TM=[]; rows=[]; cost_tab").replace("S.to_pickle(","(lambda *_:0)(").replace("pickle.dump((dict(R)","(lambda *_:0)((dict(R)")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
assert len(TM)==len(S); S['t0'],S['t1']=zip(*TM)
g0=int(pd.Timestamp('2011-01-01').timestamp()); N=int((pd.Timestamp('2026-12-26').timestamp()-g0)//900); fl=np.zeros(N); cash=np.zeros(N); no=np.zeros(N); cnt=np.zeros(N); jpy=np.zeros(N); pr={p:last(p,g0+np.arange(N)*900+60) for p in PR+[NQ]}
mae=[]
for r in S.itertuples():
    i0=(r.t0-g0+899)//900; i1=min((r.t1-g0)//900,N-1); s=1 if r.dir==b_ else -1; P=pr[r.pair][i0:i1]; lev=.82 if r.pair==NQ else (FX_[r.s]*1e5*(cl_(UJ,r.date) if r.pair[:3]=='USD' else cl_(UJ,r.date)*cl_({'EUR':E,'GBP':G,'AUD':Au}[r.pair[:3]],r.date))/1e6 if r.s in FX_ else (2.5 if r.s=='F' and r.pair==Au else LV[r.s]))
    f=(s*(P/r.entry-1)*1e4 if r.pair==NQ else s*(P-r.entry)*mult(r.pair))-r.cost; f=f*r.ypp
    if r.s=='B': f=np.maximum(f,-41*r.ypp)
    fl[i0:i1]+=f; cash[i1]+=r.pl; no[i0:i1]+=lev; cnt[i0:i1]+=1; mae.append(f.min() if len(f) else 0)
    if r.pair.endswith('JPY'): jpy[i0:i1]+=s*lev
c=cash.cumsum(); eq=c+fl; dd=np.maximum.accumulate(np.maximum(eq,0))-eq; j=dd.argmax(); T=lambda i:str(pd.Timestamp(g0+int(i)*900,unit='s'))
print('決済DD',(np.maximum.accumulate(np.maximum(c,0))-c).max()/1e4,'含み損込みDD',dd.max()/1e4,T(j),'DD開始',T(eq[:j+1].argmax()))
u=no>0; print('レバ合計 最大',no.max(),T(no.argmax()),'保有中 中央/95/99%',np.percentile(no[u],[50,95,99]).round(1),'同時最大本数',cnt.max(),'20倍超の時間割合',(no>20).mean(),'円のネット最大',jpy.max(),jpy.min())
i=no.argmax(); t=g0+i*900; print(S[(S.t0<=t)&(S.t1>t)][['date','s','pair','dir']].to_string())
o=np.argsort(fl)[:1]; print('含み損の最大',fl.min()/1e4,T(o[0])); t=g0+o[0]*900; print(S[(S.t0<=t)&(S.t1>t)][['date','s','pair','dir','pl']].to_string())
d=pd.Series(eq[::1]).groupby(np.arange(N)//96).last().diff(); w=np.argsort(d.values)[:5]; print('最悪の日(UTC)',[(T(x*96)[:10],round(d.values[x]/1e4,1)) for x in w])
S['mae']=mae; print('途中の最大含み損 EA別(万)',(S.groupby('s').mae.min()/1e4).round(1).to_dict())
q=S.groupby(['date']).pl.sum(); print('決済ベース 最悪日',q.nsmallest(3).div(1e4).round(1).to_dict())
# opposite positions on same pair at the same time
z=S.sort_values('t0'); op_=0
for p,g in z.groupby('pair'):
    bb=g[g.dir==b_][['t0','t1']].values; ss=g[g.dir==s_][['t0','t1']].values
    for x in bb: op_+=((ss[:,0]<x[1])&(ss[:,1]>x[0])).sum()
print('同じペアの両建て',op_)
