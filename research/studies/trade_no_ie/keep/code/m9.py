from s1 import *; import warnings; warnings.simplefilter('ignore')
B=A[(A.strategy=='M')&(A.date<=L_)]; X=sorted(set(B[B.pair=='EUR/USD'].date)); q={d:[float(B[(B.date==d)&(B.pair==p)].pips.iloc[0]) for p in('EUR/USD','USD/CHF')] for d in X}
o2=np.arange(-4320,3600,60); W_={p:px(p,days,'JST',o2) for p in('EUR/USD','USD/CHF','GBP/USD','AUD/USD','USD/JPY')}
for p in W_: W_[p]=pd.DataFrame(W_[p]).ffill(axis=1).values
sg={'EUR/USD':-1,'GBP/USD':-1,'AUD/USD':-1,'USD/CHF':1,'USD/JPY':1}; U={p:tr(p).rolling(14).mean().shift(1).reindex(days).values*mult(p) for p in W_}; z0=72; yd=np.array([d in q for d in days])
E,H=-W_['EUR/USD'],W_['USD/CHF']; Q=np.array([q.get(d,[np.nan]*2) for d in days])
def go9(a):
    bn,L,k,md=a; Z=np.stack([sg[p]*(W_[p][:,k:]-W_[p][:,:-k])/U[p][:,None] for p in L]); Z=Z.mean(0) if md=='mean' else Z.min(0); out=[]
    Z=np.concatenate([np.full((len(days),k),-9),Z],1)
    for t0,t1 in((7,24),(9,18),(15,23),(15,28),(8,15)):
        z=Z[:,z0+t0:z0+t1+1]
        for th in np.arange(.4,2.6,.1):
            h=z>=th; f=h.any(1); 
            if f.sum()>60 or f.sum()<4: continue
            e=z0+t0+h.argmax(1); n=int((f&yd).sum()); 
            if n<4: continue
            best=(0,0)
            for hold in range(1,31):
                i=np.where(f&yd)[0]; u=E[i,e[i]+hold]-E[i,e[i]]-Q[i,0]; v=H[i,e[i]+hold]-H[i,e[i]]-Q[i,1]; best=max(best,(int(((np.abs(u-2)<2.5)&(np.abs(v-2.4)<2.5)).sum()),hold))
            out.append((round(2*n/(f.sum()+yd.sum()),2),n,int(f.sum()),best,bn,k,md,(t0,t1),round(float(th),1)))
    return out
if __name__=='__main__':
    al=list(W_); S9={'EUR':al[:1],'CHF':al[1:2],'EUR+CHF':al[:2],'4':al[:4],'5':al}
    J=[(n,l,k,m) for n,l in S9.items() for k in(3,6,8,12,24,30,36,48) for m in('mean','min')]
    with Pool(4) as P: r=sum(P.map(go9,J),[])
    print('by date F1'); [print(*x) for x in sorted(r,key=lambda x:-x[0])[:8]]; print('by pips match'); [print(*x) for x in sorted(r,key=lambda x:(-x[3][0],-x[0]))[:8]]
