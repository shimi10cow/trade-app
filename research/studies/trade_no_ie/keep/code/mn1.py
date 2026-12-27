import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from mo import *
mi2=np.arange(-720,2880,30); T={(p,z):tab(p,z,mi2) for p in SG for z in Z}
def b(t):
    m=0; m1={p:0 for p in SG}
    for zi in Z:
        for zo in Z:
            ns={p:(np.abs(SG[p][0]*(T[p,zi][:,:,None]-T[p,zo][:,None,:])-SG[p][1]-t[p][:,None,None])<3).sum(0)*(mi2[None,:]>mi2[:,None]) for p in SG}
            m=max(m,sum(ns.values()).max()); 
            for p in SG: m1[p]=max(m1[p],ns[p].max())
    return int(m),*map(int,m1.values())
print('固定時刻 (両ペア計,EUR,CHF) 実',b(tg)); g=np.random.default_rng(2); print('でたらめ',[b({p:tg[p][q] for p in SG}) for q in(g.permutation(10) for _ in range(20))])
