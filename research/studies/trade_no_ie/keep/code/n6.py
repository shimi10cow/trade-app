from n1 import *
def cj(a):
    n,legs,z,seed=a; off=np.arange(-1440,2880,10); V=grid(legs,z,off).astype(float); q=np.concatenate([l[3] for l in legs]); q=np.random.default_rng(seed).permutation(q) if seed else q; B=[]
    for i in range(len(off)-3):
        x=V[:,i+3:i+170]-V[:,[i]]; k=np.isfinite(x); ok=k.mean(0)>.85; e=x-q[:,None]
        med=np.nanmedian(e,axis=0); mad=np.nanmedian(np.abs(e-med),axis=0); mx=np.nanmean(np.minimum(np.abs(e-med),25),axis=0); mx[~ok|(med<-1)|(med>9)]=99; j=int(np.argmin(mx)); B.append((round(float(mx[j]),2),round(float(mad[j]),1),round(float(med[j]),1),fm(int(off[i])),fm(int(off[i+3+j]))))
    return n,z,seed,len(q),sorted(B)[:4]
if __name__=='__main__':
    import warnings; warnings.simplefilter('ignore')
    S2={'A3':[leg('A3',UJ,'buy')],'A3Mon':[leg('A3',UJ,'buy',lambda d:(d+dt.timedelta(3)).day%5==0)],'A3Tue':[leg('A3',UJ,'buy',lambda d:(d+dt.timedelta(4)).day%5==0)],'A4':[leg('A4',UJ,'buy')],'M EUR':[leg('M','EUR/USD','sell')],'M CHF':S_1['M CHF'],'M':S_1['M両方']}
    J=[(n,l,z,s) for n,l in S2.items() for z in('JST','NY') for s in(0,1,2,3)]
    with Pool(4) as P: rs=P.map(cj,J,chunksize=2)
    for r in rs:
        if r[2]==0: print(r[0],r[1],r[3],*r[4],'| null',[x[4][0][0] for x in rs if x[:2]==r[:2] and x[2]])
