import io,contextlib,sys
SLV=float(sys.argv[1]); sys.argv=['x']; src=open('long.py').read()
a="rows.append((d,p,s,n,g,sp_/px_now*1e4,u,True,sp_/u*1e4))"; assert a in src
src=src.replace("for (d,_,s),u,v in zip(ev,e,x_): ","for (d,_,s),u,v,tA,tB in zip(ev,e,x_,ts(ds,'NY',-420),ts(ds,'NY',1095)): TM.append((tA,tB)); ")
b="rows.append((d,p,s,n,g,co,u[j],xm,co))"; assert b in src; src=src.replace(b,b+"; TM.append((t0[j],t1[j]))")
c="S['R']"; k="R['S'].add((ds[j],p,b_ if s>0 else s_));"; assert k in src; src=src.replace(k,k+" TM.append((t0[j],t1[j]));")
src=src.replace("rows=[]; cost_tab","TM=[]; rows=[]; cost_tab").replace("S.to_pickle(","(lambda *_:0)(").replace("pickle.dump((dict(R)","(lambda *_:0)((dict(R)")
with contextlib.redirect_stdout(io.StringIO()): exec(src)
assert len(TM)==len(S); S['t0'],S['t1']=zip(*TM)
g0=int(pd.Timestamp('2011-01-01').timestamp()); N=int((pd.Timestamp('2026-12-26').timestamp()-g0)//900); fl=np.zeros(N); cash=np.zeros(N); no=np.zeros(N); cnt=np.zeros(N); jpy=np.zeros(N); pr={p:last(p,g0+np.arange(N)*900+60) for p in PR+[NQ]}
mae=[]
MA=pd.read_pickle('mae.pkl'); assert len(MA)==len(S) and (MA.s.values==S.s.values).all()
S['mz']=MA.mae.values
for r in S.itertuples():
    i0=(r.t0-g0+899)//900; i1=min((r.t1-g0)//900,N-1); s=1 if r.dir==b_ else -1; P=pr[r.pair][i0:i1]; lev=.82 if r.pair==NQ else (FX_[r.s]*1e5*(cl_(UJ,r.date) if r.pair[:3]=='USD' else cl_(UJ,r.date)*cl_({'EUR':E,'GBP':G,'AUD':Au}[r.pair[:3]],r.date))/1e6 if r.s in FX_ else (2.5 if r.s=='F' and r.pair==Au else LV[r.s]))
    f=(s*(P/r.entry-1)*1e4 if r.pair==NQ else s*(P-r.entry)*mult(r.pair))-r.cost; f=f*r.ypp
    if r.s=='B': f=np.maximum(f,-41*r.ypp)
    pl_=r.pl
    if SLV and r.pair!=NQ and r.s!='B' and r.mz+r.cost>=SLV:
        L_=-SLV*1.05*r.ypp; h_=np.where(f<=-SLV*r.ypp)[0]; z_=h_[0] if len(h_) else len(f); f=f.copy(); f[z_:]=L_; f=np.maximum(f,L_); pl_=L_
    fl[i0:i1]+=f; cash[i1]+=pl_; no[i0:i1]+=lev; cnt[i0:i1]+=1; mae.append(f.min() if len(f) else 0)
    if r.pair.endswith('JPY'): jpy[i0:i1]+=s*lev
c=cash.cumsum(); eq=c+fl; dd=np.maximum.accumulate(np.maximum(eq,0))-eq; j=dd.argmax(); T=lambda i:str(pd.Timestamp(g0+int(i)*900,unit='s'))
print('決済DD',(np.maximum.accumulate(np.maximum(c,0))-c).max()/1e4,'含み損込みDD',dd.max()/1e4,T(j),'DD開始',T(eq[:j+1].argmax()))
u=no>0; 
d=pd.Series(eq).groupby(np.arange(N)//96).last().diff(); print('SL',SLV,'合計',round(cash.sum()/1e4),'最悪日',round(d.min()/1e4,1))
