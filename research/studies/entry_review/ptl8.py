"""12/25 propulsion TL v7: like v5, but after a break the next line starts from the correction low once price makes a new high
(the user's 'recent highs/lows, redraw after a break', CHART_READING 7-9/7-10)."""
exec(open('ptl5.py').read().split("def gen(tf)")[0]); KEEP=int(os.environ.get("KEEP","1"))
def frac(x,i,tr): s=x[i-K:i+K+1]; return x[i]==(s.min() if tr>0 else s.max())
def gen(tf):
    J,h,l,c,A,L=BAR[tf]; st=DW[tf]['st']; out=[]
    x=lambda tr:(l if tr>0 else h)
    for si,(ts,tr,pa0,ta0) in enumerate(st):
        if tr not in(1,-1) or (si and st[si-1][1]==tr): continue
        nx=[r[0] for r in st[si+1:] if r[1]!=tr]; tend=nx[0] if nx else J[-1]
        X=x(tr); ta,pa=int(ta0),float(pa0); ia=J.searchsorted(ta+1)
        i=J.searchsorted(ts)  # start scanning when the trend is known
        i=max(i,ia+K); cur=None; state='live'; ext=None; clow=None; ci=None
        while i<len(J)-K and J[i]<=tend:
            # confirmation of a fractal at i-K
            j=i-K
            if state=='live':
                if j>ia and frac(X,j,tr) and tr*(X[j]-pa)>0:
                    tb,pb=int(J[j]-L),float(X[j])
                    ln=lambda t,pa=pa,ta=ta,pb=pb,tb=tb:pa+(pb-pa)*(t-ta)/(tb-ta)
                    if all(tr*(c[k]-ln(J[k]-L))>=0 for k in range(ia+1,i+1)):
                        if cur: out.append(cur+(None,))
                        cur=(ta,pa,tb,pb,tr,int(J[i]))
                if cur:
                    ln=lambda t,q=cur:q[1]+(q[3]-q[1])*(t-q[0])/(q[2]-q[0])
                    if tr*(c[i]-ln(J[i]-L))< -TOL*A[i]:
                        out.append(cur+(int(J[i]),)); cur=None; state='broken'
                        ext=(h if tr>0 else l)[ia:i+1]; ext=ext.max() if tr>0 else ext.min(); clow=X[i]; ci=i
            else:
                if tr*(X[i]-clow)<0: clow=X[i]; ci=i
                if tr*(c[i]-ext)>0:   # new high: the trend went on
                    if KEEP and tr*(clow-pa)>0:   # 12/25: keep the origin, redraw through the correction low (gentler line, 2→3点目)
                        tb,pb=int(J[ci]-L),float(clow); cur=(ta,pa,tb,pb,tr,int(J[i]))
                    else:
                        ta,pa,ia=int(J[ci]-L),float(clow),ci
                    state='live'
            i+=1
        if cur: out.append(cur+(None,))
    return [(a,b,c_,d,e,br,cf) for (a,b,c_,d,e,cf,br) in out]
exec("G={tf"+open('ptl5.py').read().split("G={tf")[1])
