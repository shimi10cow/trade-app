import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h1.py').read())
y=g.y.values; s=g.s.values; sh=np.array([60*SH(x) for x in g.date]); fri=np.array([x.weekday()==4 for x in g.date])
def grid(tz,ms): 
    t=np.array([[T(x,tz,m).as_unit('ns').value for m in ms] for x in g.date]); return c[np.searchsorted(ix,t-60*10**9,side='right')-1]
MJ=np.arange(300,2101,15); MN=np.arange(-480,1561,15); W={'JST':(MJ,grid('Asia/Tokyo',MJ)),'JST+':(MJ,None),'NY':(MN,grid('America/New_York',MN))}
W['JST+']=(MJ,np.array([np.interp(MJ+h,MJ,row) if False else row[np.clip(np.searchsorted(MJ,MJ+h),0,len(MJ)-1)] for h,row in zip(sh,W['JST'][1])]))
o=[]
for en,(em,E) in W.items():
    for i,a in enumerate(em):
        if en=='NY' and a>720 or en!='NY' and a>1440: continue
        for xn,(xm,X) in W.items():
            Z=s[:,None]*(X-E[:,[i]])
            for fn,f in(('そのまま',1),('価格/25000',(E[:,i]/25000)[:,None]),('25000/価格',(25000/E[:,i])[:,None]),('ドル円固定',(155/g.uj.values)[:,None])):
                V=Z*f; e=np.abs(V-3-y[:,None]); tol=np.maximum(8,.04*np.abs(y))[:,None]; n=(e<tol).sum(0); md=np.median(e,axis=0)
                for j in np.argsort(-n)[:2]: o.append((int(n[j]),round(float(md[j]),1),en,a/60,xn,xm[j]/60,fn))
                j=int(np.argmin(md)); o.append((int(n[j]),round(float(md[j]),1),en,a/60,xn,xm[j]/60,fn))
o=sorted(set(o),key=lambda t:(-t[0],t[1])); print('一致数順',*o[:12],sep='\n '); o.sort(key=lambda t:t[1]); print('誤差順',*o[:8],sep='\n ')
