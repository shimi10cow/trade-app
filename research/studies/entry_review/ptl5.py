"""12/25 propulsion TL v5 ("live line"): origin = the Dow low that started the trend, 2nd point = each later small pullback low
(fractal K) that keeps the line under all closes; redraw to the newest pullback low while unbroken; once a close breaks it, no redraw on this TF."""
exec(open('tlu.py').read().split("R=[]")[0])
K=int(os.environ.get('K','2')); TOL=float(os.environ.get('TOL','0')); NB=int(os.environ.get('NB','1'))
def gen(tf):
    J,h,l,c,A,L=BAR[tf]; st=DW[tf]['st']; PV=DW[tf]['piv']; out=[]
    for si,(ts,tr,pa0,ta0) in enumerate(st):
        if tr not in(1,-1) or (si and st[si-1][1]==tr): continue
        nx=[r[0] for r in st[si+1:] if r[1]!=tr]; tend=nx[0] if nx else J[-1]
        ta,pa=int(ta0),float(pa0); ia=J.searchsorted(ta+1)
        x=(l if tr>0 else h)
        i=ia+K; broken=False
        while i<len(J)-K and J[i]<=tend+3*1440 and not broken:
            seg=x[i-K:i+K+1]
            if (tr>0 and x[i]==seg.min()) or (tr<0 and x[i]==seg.max()):
                tb,pb=int(J[i]-L),float(x[i])
                if tr*(pb-pa)>0:
                    ln=lambda t:pa+(pb-pa)*(t-ta)/(tb-ta)
                    ok=all(tr*(c[k]-ln(J[k]-L))>=0 for k in range(ia+1,i+1))
                    if ok:
                        # break after confirmation
                        run=0; br=None
                        for k in range(i+K,min(len(J),i+K+400)):
                            # a newer pullback low supersedes this line: stop scanning (handled by the next line)
                            if tr*(c[k]-ln(J[k]-L))< -TOL*A[k]: run+=1
                            else: run=0
                            if run>=NB: br=int(J[k]); break
                        out.append((ta,pa,tb,pb,tr,br,int(J[i+K])))
                        # stop when the line breaks before the next pullback low appears
                        nxt=[k for k in range(i+1,min(len(J)-K,i+400)) if ((tr>0 and x[k]==x[k-K:k+K+1].min()) or (tr<0 and x[k]==x[k-K:k+K+1].max())) and tr*(x[k]-pa)>0]
                        if br and (not nxt or br<J[nxt[0]+K]): broken=True
            i+=1
    return out
G={tf:gen(tf) for tf in ('H4','H1')}
yrs=sum((b-a) for _,a,b in WIN)/1440/365
for tf in G:
    g=[x for x in G[tf] if any(a<=x[2]<=b for _,a,b in WIN)]
    print(tf,'線',round(len(g)/yrs),'本/年  割れ',round(sum(1 for x in g if x[5])/yrs/52,2),'回/週')
# your propulsion lines (side == your view at the 2nd point)
M=collections.Counter()
for o in U:
    tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
    g=[x for x in G[tf] if x[4]==v and abs(x[0]-o['t1'])<=2*L]
    gm=[x for x in g if abs(x[2]-o['t2'])<=2*L]
    am=[r for r in PT[tf] if r[6]==v and abs(r[2]-o['t1'])<=2*L and abs(r[4]-o['t2'])<=2*L]
    M[(tf,'新:同じ線' if gm else ('新:起点だけ同じ' if g else '新:起点も違う'),'今:同じ線' if am else '今:違う')]+=1
for k in sorted(M): print(k,M[k])
print({tf:(sum(v for k,v in M.items() if k[0]==tf and k[1]=='新:同じ線'),sum(v for k,v in M.items() if k[0]==tf and k[2]=='今:同じ線'),sum(v for k,v in M.items() if k[0]==tf)) for tf in G})
