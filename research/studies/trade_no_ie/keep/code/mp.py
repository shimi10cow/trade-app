from mo import P,SG,Z,ds,tg,pd,np
for p in SG:
  R=[]
  for zi in('JST','LDN'):
    b0=np.array([pd.Timestamp(d).tz_localize(Z[zi]).value for d in ds]); 
    for i in range(1020 if zi=='JST' else 540,1141 if zi=='JST' else 661,5):
      a=P(p,b0+i*60*10**9)
      for zo in Z:
        b=np.array([pd.Timestamp(d).tz_localize(Z[zo]).value for d in ds]); 
        for j in range(0,3000,15):
          t=b+j*60*10**9
          if (t<=b0+i*60*10**9).any(): continue
          q=np.abs(SG[p][0]*(a-P(p,t))-SG[p][1]-tg[p]); R.append((int((q<3).sum()),round(float(np.minimum(q,20).sum())),zi,round(i/60,2),zo,j/60))
  R.sort(key=lambda r:(-r[0],r[1])); print(p,*R[:6],sep='\n')
