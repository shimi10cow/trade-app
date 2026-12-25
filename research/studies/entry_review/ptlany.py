exec(open('ptlwhy.py').read().split('res=collections.Counter(); per')[0])
def any_alive(tf,v,t,days,tol=0.0):
    J,h,l,c,A,L=BAR[tf]
    for r in PT[tf]:
        if r[6]!=v or r[4]>t or r[2]<t-days*1440: continue
        if not(r[7] and r[7]<=t): return True
        if tol:   # broken only if the close went beyond by tol ATR
            k0=J.searchsorted(r[7]); k1=J.searchsorted(t,'right')
            ln=lambda tt:r[3]+(r[5]-r[3])*(tt-r[2])/(r[4]-r[2])
            if not any(v*(c[k]-ln(J[k]-L))< -tol*A[k] for k in range(k0,k1)): return True
    return False
for days in (10,20,40):
  for tol in (0,0.3):
    res=collections.Counter()
    for o in U:
        tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
        if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
        ub=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v) or o['t2']+10*1440
        for t in range(o['t2']+L,min(ub+2*1440,o['t2']+15*1440),60):
            u=t<ub; p=any_alive(tf,v,t,days*(1 if tf=='H4' else 0.25),tol); res[(tf,'n')]+=1; res[(tf,'ok')]+=p==u
            res[(tf,'生→割')]+=u and not p; res[(tf,'割→生')]+=p and not u
    print(days,tol,{tf:f"一致 {100*res[(tf,'ok')]/res[(tf,'n')]:.0f}%  あなた生・自動割れ {100*res[(tf,'生→割')]/res[(tf,'n')]:.0f}%  逆 {100*res[(tf,'割→生')]/res[(tf,'n')]:.0f}%" for tf in('H4','H1')})
