from n1 import *; import warnings; warnings.simplefilter('ignore')
B=A[(A.strategy=='M')&(A.date<=L_)]; ds=[d for d in sorted(set(B[B.pair=='EUR/USD'].date))]
q=np.array([[float(B[(B.date==d)&(B.pair==p)].pips.iloc[0]) for p in('EUR/USD','USD/CHF')] for d in ds])
st=5; off=np.arange(-1440,5760,st); N=len(off); K=int(48*60/st)
def match(E,H,q,tol=2.0):
    m=np.zeros((N,K),bool)
    for k in range(2,K):
        u=E[k:]-E[:-k]-q[0]-2.0; v=H[k:]-H[:-k]-q[1]-2.4; m[:N-k,k]=(np.abs(u)<tol)&(np.abs(v)<tol)
    return m
for tz in('NY','JST'):
    E=-px('EUR/USD',ds,tz,off);H=px('USD/CHF',ds,tz,off); ms=[match(E[i],H[i],q[i]) for i in range(len(ds))]
    a,k=np.where(ms[0]); 
    cl={}
    for x,y in zip(a,k): cl.setdefault((off[x]//60,off[x]//60*0+(off[x]+y*st)//60),0); cl[(off[x]//60,(off[x]+y*st)//60)]=cl.get((off[x]//60,(off[x]+y*st)//60),0)+1
    print(tz,'4/8 joint windows (hour bins)',[(fm(int(i*60)),fm(int(j*60)),c) for (i,j),c in sorted(cl.items(),key=lambda z:-z[1]) if c][:25])
    # fixed entry/exit smoothing: window +-10min counts days
    S=np.zeros((N,K),np.int16)
    for m in ms:
        t=m.copy(); 
        for dx in(-2,-1,1,2): t|=np.roll(m,dx,0)
        u=t.copy()
        for dx in(-2,-1,1,2): u|=np.roll(t,dx,1)
        S+=u
    o=np.argsort(S,axis=None)[::-1][:400]; seen=[]
    for z in o:
        x,y=divmod(int(z),K)
        if any(abs(x-p)<12 and abs(y-r)<12 for p,r,_ in seen): continue
        seen.append((x,y,int(S[x,y])))
        if len(seen)>=8: break
    print('  best ±10min',[(fm(int(off[x])),fm(int(off[x]+y*st)),c,[S_(d)[3:8] for d,m in zip(ds,ms) if m[max(0,x-2):x+3,max(0,y-2):y+3].any()]) for x,y,c in seen])
    # entry fixed / exit free within 30h; exit fixed / entry free
    en=np.array([m[:,:360].any(1) for m in ms]).astype(int); enS=sum(en); print('  fixed entry',[(fm(int(off[x])),int(enS[x])) for x in np.argsort(-enS)[:10]])
    ex=np.zeros((len(ds),N),bool)
    for i,m in enumerate(ms):
        a,k=np.where(m[:,:360]); b=a+k; ex[i,b[b<N]]=True
    e=ex.sum(0); print('  fixed exit',[(fm(int(off[x])),int(e[x])) for x in np.argsort(-e)[:10]])
    # per-leg single: allow different times for each leg, report closest per day for EUR 02:45-05:35 family
    if tz=='NY':
        for a_,b_ in((165,335),(180,335),(180,420),(120,420),(180,360),(60,420),(0,420)):
            x,y=(a_+1440)//5,(b_+1440)//5; print('   ',fm(a_),fm(b_),'EUR',(E[:,y]-E[:,x]-q[:,0]).round(1),'CHF',(H[:,y]-H[:,x]-q[:,1]).round(1))
