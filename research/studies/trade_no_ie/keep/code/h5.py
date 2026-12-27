import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h1.py').read())
s=g.s.values; b=g.day_start_balance.values; z=g.pl.values/b*1e4; op=d.open.values; hi=d.high.values; lo=d.low.values; mon=np.array([x.weekday()==0 for x in g.date])
def fwd(tz,ms): t=np.array([[T(x,tz,m).as_unit('ns').value for m in ms] for x in g.date]); return op[np.minimum(np.searchsorted(ix,t),len(op)-1)]
def bwd(tz,ms): t=np.array([[T(x,tz,m).as_unit('ns').value for m in ms] for x in g.date]); return c[np.searchsorted(ix,t-60*10**9,side='right')-1]
en=np.arange(-420,-235,5); ej=np.arange(360,665,5); xn=np.arange(840,1561,5); xj=np.arange(1560,2041,5)
W={('NY',a):v for a,v in zip(en,fwd('America/New_York',en).T)}|{('JST',a):v for a,v in zip(ej,fwd('Asia/Tokyo',ej).T)}
X={('NY',a):v for a,v in zip(xn,bwd('America/New_York',xn).T)}|{('JST',a):v for a,v in zip(xj,bwd('Asia/Tokyo',xj).T)}
xk=list(X); XX=np.array([X[k] for k in xk]).T; o=[]
Ls=np.arange(.7,.9,.01)
for k,E in W.items():
    R_=s[:,None]*(XX/E[:,None]-1)*1e4
    for L in Ls:
        for cst in(0,.5,1,1.5):
            e=np.abs(L*R_-cst-z[:,None]); n=(e<np.maximum(1.5,.03*np.abs(z))[:,None]).sum(0)
            for j in np.argsort(-n)[:3]: o.append((int(n[j]),round(float(np.median(e[:,j])),2),k,xk[j],round(float(L),2),cst))
o.sort(key=lambda t:(-t[0],t[1])); 
f=lambda k:f'{k[0]} {k[1]//60}:{k[1]%60:02d}'
for r in o[:14]: print(r[0],r[1],'入',f(r[2]),'出',f(r[3]),'倍率',r[4],r[5])
r=o[0]; L=r[4]; E=W[r[2]]; m=L*s*(X[r[3]]/E-1)*1e4-r[5]
print('外れた取引と、同じ入口で合う出口の時刻(NY)')
allm=np.arange(-240,1021,1); PM=bwd('America/New_York',allm)
for i in range(len(g)):
    if abs(m[i]-z[i])<max(1.5,.03*abs(z[i])): continue
    q=L*s[i]*(PM[i]/E[i]-1)*1e4-r[5]; h=allm[np.abs(q-z[i])<1.2]; seg=[]; 
    for a in h:
        if seg and a-seg[-1][1]<=20: seg[-1][1]=a
        else: seg.append([a,a])
    print(str(g.date[i])[2:],'月火水木金'[g.date[i].weekday()],'夏' if summer[i] else '冬',g.dir[i][0],'実',round(z[i],1),'計',round(m[i],1),'範囲',round(np.nanmin(q)),round(np.nanmax(q)),[f'{a//60}:{a%60:02d}-{c_//60}:{c_%60:02d}' for a,c_ in seg][-7:])
