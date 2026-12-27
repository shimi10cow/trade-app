"""where does 'alive' disagree? split hours by: your line alive & auto broken, your line broken & auto alive. With the current auto (PT)."""
exec(open('ptlst.py').read().split("res=collections")[0].replace("G={tf:gen(tf) for tf in ('H4','H1')}","G={}"))
res=collections.Counter(); per=[]
for o in U:
    tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
    ub0=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v); ub=ub0 or o['t2']+10*1440
    a=b=n=0
    for t in range(o['t2']+L,min(ub+2*1440,o['t2']+15*1440),60):
        u=t<ub; p=pt_alive(tf,v,t); n+=1
        if u and not p: a+=1
        if p and not u: b+=1
    res[(tf,'あなた生・自動割れ')]+=a; res[(tf,'あなた割れ・自動生')]+=b; res[(tf,'全')]+=n
    per.append((tf,f(o['t1']),f(o['t2']),f(ub0) if ub0 else '-',round(a/max(1,n),2),round(b/max(1,n),2)))
print(res)
for p in sorted(per,key=lambda p:-p[4])[:12]: print(p)
