exec(open("tlu.py").read().split("R=[]")[0])
import sys
P4n=json.load(open(os.environ.get('PF','ptl4.json')))
def alive(rows,v,t): return any(r[6]==v and r[0]<=t<r[1] and not(r[7] and r[7]<=t) for r in rows)
res=collections.Counter()
for o in U:
    tf=o['tf']
    if tf!='H4': continue
    J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
    ub=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v) or o['t2']+10*1440
    for t in range(o['t2']+L,min(ub+2*1440,o['t2']+15*1440),60):
        u=t<ub; res['n']+=1
        a=alive(P4n['H4'],v,t); b=alive(PT['H4'],v,t)
        res['新']+=a==u; res['今']+=b==u; res['新 生→割']+=u and not a; res['新 割→生']+=a and not u; res['今 生→割']+=u and not b; res['今 割→生']+=b and not u
n=res['n']; print({k:f"{100*v/n:.0f}%" for k,v in res.items() if k!='n'},n)
import datetime
g=lambda s:int((datetime.datetime.strptime(s,'%y-%m-%d %H:%M').replace(tzinfo=datetime.UTC).timestamp())//60)
for s,e in [('03-09-03','03-10-05'),('10-03-26','10-04-10'),('18-02-16','18-03-10'),('18-04-06','18-04-25'),('18-04-19','18-05-12')]:
    print('---',s)
    for r in P4n['H4']:
        if g(s+' 00:00')-1440<=r[2]<=g(e+' 00:00') : print('  ','上' if r[6]>0 else '下',f(r[2]),'→',f(r[4]),'使える',f(r[0]),'〜',f(r[1]),'本当に割れた',f(r[7]) if r[7] else '-')
