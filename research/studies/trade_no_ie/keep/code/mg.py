from mo import P,SG,Z,ds,tg,dt,pd,np
H=60*60*10**9; ub={dt.date(2025,7,31):18,dt.date(2026,6,18):19}
C={}
for k,d in enumerate(ds):
    J=pd.Timestamp(d).tz_localize('Asia/Tokyo').value; en=np.arange(16*60+55,ub.get(d,24)*60+1,5); ex=np.arange(17*60,72*60,5)
    e=0; 
    M=[]
    for p in SG:
        a=P(p,J+en*60*10**9); b=P(p,J+ex*60*10**9); M.append(SG[p][0]*(a[:,None]-b[None,:])-SG[p][1]-tg[p][k])
    err=np.maximum(np.abs(M[0]),np.abs(M[1])); ok=ex[None,:]>en[:,None]+10; err=np.where(ok,err,99); C[d]=(en,ex,err)
    i,j=np.unravel_index(err.argmin(),err.shape); print(d,'最小誤差',round(err.min(),1),en[i]/60,round(ex[j]/60,2),'±2候補',(err<2).sum())
off={(z,d):(pd.Timestamp(d).tz_localize(Z[z]).value-pd.Timestamp(d).tz_localize('Asia/Tokyo').value)//(60*10**9) for z in Z for d in ds}
for tol in(2,3,4):
  R=[]
  for z in Z:
    for kind in('入','出','保有'):
      import collections; c=collections.defaultdict(set)
      for d,(en,ex,err) in C.items():
        for i,j in zip(*np.where(err<tol)):
          v=en[i]-off[z,d] if kind=='入' else ex[j]-off[z,d] if kind=='出' else ex[j]-en[i]; c[v].add(d)
      R+=[(len(s),z,kind,v/60) for v,s in c.items()]
  R.sort(key=lambda r:-r[0]); print(tol,[(a,b,c,round(e,2)) for a,b,c,e in R[:16]])
