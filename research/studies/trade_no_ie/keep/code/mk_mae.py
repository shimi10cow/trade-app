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
q=S[(S.pair!=NQ)&(S.mae>=150)].sort_values('mae',ascending=False); S.to_pickle('mae.pkl')
import pickle
pickle.dump(dict(zq=zq,sJ=sJ,sK1=sK1,sK2=sK2,sO=sO,m5=m5),open('sig.pkl','wb'))
