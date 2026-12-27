from n1 import *; import warnings; warnings.simplefilter('ignore')
Mx=A[A.strategy=='M']
def scan(a):
    n,legs,z1,z2,lo,hi,seed=a; off=np.arange(lo,hi,5); V=grid(legs,z1,off); X=V if z1==z2 else grid(legs,z2,off); q=np.concatenate([l[3] for l in legs]).astype(np.float32); q=np.random.default_rng(seed).permutation(q) if seed else q; B=[];E=[]
    for i in range(len(off)-3):
        e=X[:,i+3:i+450]-V[:,[i]]-q[:,None]-2.2; ab=np.nan_to_num(np.abs(e),nan=30); h=(ab<1.8).sum(0); m=np.minimum(ab,20).mean(0); j=int(h.argmax()); B.append((int(h[j]),fm(int(off[i])),fm(int(off[i+3+j])))); j=int(m.argmin()); E.append((round(float(m[j]),2),fm(int(off[i])),fm(int(off[i+3+j]))))
    return n,z1,z2,seed,len(q),sorted(B,reverse=True)[:3],sorted(E)[:3]
if __name__=='__main__':

    print('--all trades on those days'); 
    for d in sorted(set(Mx.date)): print(S_(d),' '.join(f"{q.pair}{q.dir[0]}{q.r:.3f}[{q.strategy}]{q.pips:.0f}" for q in A[(A.date==d)&A.pair.notna()&A.r.notna()].itertuples()))
    e=leg('M','EUR/USD','sell'); c=leg('M','USD/CHF','buy',lambda d:d not in nas); ca=leg('M','USD/CHF','buy')
    J=[(n,l,a,b,-1440,4000,s) for n,l in(('EUR',[e]),('CHF',[c]),('CHF全',[ca]),('両方',[e,c])) for a,b in(('JST','JST'),('NY','NY'),('LDN','LDN'),('JST','NY'),('NY','JST')) for s in(0,1,2)]
    with Pool(4) as P: rs=P.map(scan,J,chunksize=1)
    for r in rs:
        if r[3]==0: print(r[0],r[1],r[2],r[4],r[5],r[6],'null',[(x[5][0][0],x[6][0][0]) for x in rs if x[:3]==r[:3] and x[3]])
