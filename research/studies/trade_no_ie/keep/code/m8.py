from n1 import *; import warnings; warnings.simplefilter('ignore')
B=A[(A.strategy=='M')&(A.date<=L_)]; ds=[d for d in sorted(set(B[B.pair=='EUR/USD'].date))]
q=np.array([[float(B[(B.date==d)&(B.pair==p)].pips.iloc[0]) for p in('EUR/USD','USD/CHF')] for d in ds])
st=5; off=np.arange(-1440,5760,st); N=len(off); K=int(48*60/st)
def match(E,H,q,tol=2.0):
    m=np.zeros((N,K),bool)
    for k in range(2,K):
        u=E[k:]-E[:-k]-q[0]-2.0; v=H[k:]-H[:-k]-q[1]-2.4; m[:N-k,k]=(np.abs(u)<tol)&(np.abs(v)<tol)
    return m

rng=np.random.default_rng(5)
for tz in('JST','LDN','NY'):
    E=-px('EUR/USD',ds,tz,off);H=px('USD/CHF',ds,tz,off); win=(off>=-600)&(off<1800)
    def score(q):
        ms=[match(E[i],H[i],q[i]) for i in range(len(ds))]; return ms,sum(m[:,:360].any(1).astype(int) for m in ms)
    ms,s=score(q); print(tz,'real entry max',s[win].max(),[fm(int(o)) for o in off[win&(s==s[win].max())]][:12],'null max',[int(score(q[rng.permutation(8)])[1][win].max()) for _ in range(8)])
    if tz=='JST':
        for x0 in(905,910,915):
            x=(x0+1440)//5; print(' entry',fm(x0)); 
            for d,m in zip(ds,ms): ks=np.where(m[x,:360])[0]; print('   ',S_(d),[fm(int(x0+5*k)) for k in ks][:10])
# leg-specific times: does each leg have its own fixed time (separate EAs)? leave-one/two-out robust: count within 1.8 for leg, trimmed error
for n,V0,j in(('EUR','EUR/USD',0),('CHF','USD/CHF',1)):
    for tz in('NY','LDN','JST'):
        V=(-1 if j==0 else 1)*px(V0,ds,tz,off).astype(np.float32); R=[]
        def tr_(q):
            R=[]
            for k in range(2,300):
                u=np.abs(V[:,k:]-V[:,:-k]-q[:,None]-2.2); u=np.sort(np.nan_to_num(u,nan=50),axis=0)[:6].mean(0); x=int(u.argmin()); R.append((round(float(u[x]),2),fm(int(off[x])),fm(int(off[x]+5*k))))
            return sorted(R)[:3]
        print(n,tz,tr_(q[:,j]),'null',[tr_(rng.permutation(q[:,j]))[0][0] for _ in range(5)])
