from mo import P,SG,Z,ds,tg,dt,pd,np
def f(p,k,t): return SG[p][0]*(P(p,t[0])-P(p,t[1]))-SG[p][1]-tg[p][k]
for h in(16,16.5,17,17.5,18):
  for z in('JST','LDN'):
    hh=h if z=='JST' else h-8
    print(z,hh)
    for k,d in enumerate(ds):
      b=pd.Timestamp(d).tz_localize(Z[z]).value; a=b+int(hh*60)*60*10**9; J=pd.Timestamp(d).tz_localize('Asia/Tokyo').value
      o=[]
      for p in SG:
        ts=[a+m*60*10**9 for m in range(5,14*60,5)]; hit=[round((t-J)/3.6e12,1) for t in ts if abs(f(p,k,(a,t)))<1.5]; w=[]; 
        for x in hit:
          if w and x-w[-1][1]<=.21: w[-1][1]=x
          else: w.append([x,x])
        o.append(' '.join(f'{u:g}-{v:g}' if u!=v else f'{u:g}' for u,v in w))
      print('  ',d,'EUR',o[0],'| CHF',o[1])
