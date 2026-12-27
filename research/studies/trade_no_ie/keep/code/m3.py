from n1 import *; import warnings; warnings.simplefilter('ignore')
B=A[(A.strategy=='M')&(A.date<=L_)]; ds=[d for d in sorted(set(B[B.pair=='EUR/USD'].date))]
q=np.array([[float(B[(B.date==d)&(B.pair==p)].pips.iloc[0]) for p in('EUR/USD','USD/CHF')] for d in ds])
for st in(60,30,15):
  for tz in('JST','NY'):
    off=np.arange(-600,2700,st); E=-px('EUR/USD',ds,tz,off); H=px('USD/CHF',ds,tz,off); N=len(off)
    def M(q,ce=1.9,ch=2.2,tol=1.7):
        a=np.abs(E[:,None,:]-E[:,:,None]-q[:,0][:,None,None]-ce)<tol; b=np.abs(H[:,None,:]-H[:,:,None]-q[:,1][:,None,None]-ch)<tol; return a&b   # [day,entry,exit]
    def stats(m):
        o={}
        o['hold']=max((int(np.array([np.diagonal(x,k).any() for x in m]).sum()),k*st/60) for k in range(1,min(N,int(26*60/st))))
        o['exit']=max((int(m[:,:,j][:,max(0,j-int(24*60/st)):j].any(1).sum()),fm(int(off[j]))) for j in range(2,N))
        o['entry']=max((int(m[:,i,i+1:i+int(24*60/st)].any(1).sum()),fm(int(off[i]))) for i in range(N-2))
        o['both']=max((int(x),fm(int(off[k//N])),fm(int(off[k%N]))) for k,x in enumerate((np.triu(np.ones((N,N)),1)*m.sum(0)).ravel())  )
        return o
    m=M(q); print(st,tz,'n',len(ds),stats(m),'match pairs/day',m.sum((1,2)))
    rng=np.random.default_rng(3); print('    null',[{k:v[0] for k,v in stats(M(q[rng.permutation(len(q))])).items()} for _ in range(4)])
# entry at yesterday's levels & fixed exit
def lv(p):
    d=DY[p]; f=lambda s:s.shift(1).reindex(ds).values*1e4; return dict(prevlow=f(d.l),prevhigh=f(d.h),prevclose=f(d.c),low2=f(d.l.rolling(2).min()),high2=f(d.h.rolling(2).max()),mid=f((d.h+d.l)/2))
off=np.arange(0,2400,15); R=[]
for tz in('JST','NY'):
    E=px('EUR/USD',ds,tz,off);H=px('USD/CHF',ds,tz,off); le,lc=lv('EUR/USD'),lv('USD/CHF')
    for a,b in(('prevlow','prevhigh'),('prevclose','prevclose'),('low2','high2'),('mid','mid')):
        e=np.minimum(np.abs((le[a][:,None]-E)-q[:,[0]]-1.5),25); h=np.minimum(np.abs((H-lc[b][:,None])-q[:,[1]]-1.5),25)
        j=np.nanargmin(np.nanmean(e,0)); k=np.nanargmin(np.nanmean(h,0)); R.append((a,tz,fm(int(off[j])),round(float(np.nanmean(e[:,j])),1),fm(int(off[k])),round(float(np.nanmean(h[:,k])),1)))
print('level entry',R)
