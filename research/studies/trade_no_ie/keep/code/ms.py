from mo import P,SG,Z,ds,tg,dt,pd,np
mn=60*10**9; J0=[pd.Timestamp(d).tz_localize(Z['JST']).value for d in ds]; J=dt.date
# entry order bounds (JST minutes)
lo={J(2025,4,7):840,J(2025,4,8):840,J(2025,7,31):1020,J(2026,6,18):1020,J(2026,9,17):1020,J(2026,6,8):511,J(2026,11,11):840}; hi={J(2025,4,7):1380,J(2025,4,8):1380,J(2025,7,31):1080,J(2026,6,18):1140,J(2026,9,17):1320,J(2026,6,8):1380}
en=np.arange(480,1441,30); xs=np.arange(480,2400,30)
S={p:np.array([P(p,j+xs*mn) for j in J0]) for p in SG}; ei=np.searchsorted(xs,en)
def E(tgt):
    e=0
    for p in SG: e=np.maximum(e,np.abs(SG[p][0]*(S[p][:,ei][:,:,None]-S[p][:,None,:])-SG[p][1]-tgt[p][:,None,None]))
    for k,d in enumerate(ds): e[k,(en<lo.get(d,480))|(en>hi.get(d,1440))]=99
    return e
offs={z:np.array([(pd.Timestamp(d).tz_localize(Z[z]).value-j)//mn for d,j in zip(ds,J0)]) for z in Z}
def best(tgt,tol=2.5):
    ok=E(tgt)<tol; R=[]
    for hold in range(30,901,30):
        for z in(None,'JST','LDN','NY'):
            for cap in((None,) if z is None else range(1080 if z=='JST' else 600 if z=='LDN' else 300,1801 if z=='JST' else 1381 if z=='LDN' else 1081,60)):
                n=[]
                for k in range(len(ds)):
                    x=en+hold
                    if cap is not None: x=np.minimum(x,cap+offs[z][k])
                    v=[en[i]/60 for i in range(len(en)) if x[i]>en[i] and (x[i]-480)%30==0 and ok[k,i,(x[i]-480)//30]]; n.append(v)
                R.append((sum(bool(v) for v in n),hold/60,z,cap and cap/60,n))
    R.sort(key=lambda r:-r[0]); return R
r=best(tg); print('実データ',[x[:4] for x in r[:8]]); print([(str(d),v) for d,v in zip(ds,r[0][4])])
g=np.random.default_rng(1); print('でたらめ',[best({p:tg[p][q] for p in SG})[0][0] for q in (g.permutation(len(ds)) for _ in range(12))])
