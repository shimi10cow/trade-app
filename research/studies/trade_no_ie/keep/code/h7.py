import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h1.py').read())
s=g.s.values; b=g.day_start_balance.values; z=g.pl.values/b*1e4; lot=g.lot.values; uj_=g.uj.values
ms=np.arange(-1440,2881,15)
def bwd(tz,ms):
    t=np.array([(pd.DatetimeIndex([pd.Timestamp(x)+pd.Timedelta(minutes=int(m)) for m in ms]).tz_localize(tz,ambiguous=np.ones(len(ms),bool),nonexistent='shift_forward').tz_convert('UTC').as_unit('ns').asi8) for x in g.date]); return c[np.searchsorted(ix,t-60*10**9,side='right')-1]
N=bwd('America/New_York',ms); J=bwd('Asia/Tokyo',ms)
Ls=np.arange(.7,.92,.02)
def best(z,full=False):
    tol=np.maximum(2.,.03*np.abs(z)); out=[]
    for nE,E in(('NY',N),('JST',J)):
        for i in range(0,len(ms)):
            a=ms[i]
            if not(-720<=a<=720): continue
            R_=s[:,None]*(np.concatenate([N,J],1)/E[:,[i]]-1)*1e4; xm=np.concatenate([ms,ms]); 
            va=(xm>a+120)|False
            cb=None
            for L in Ls:
                n=(np.abs(L*R_-.8-z[:,None])<tol[:,None]).sum(0)*va
                j=int(np.argmax(n)); out.append((int(n[j]),nE,a/60,'NY' if j<len(ms) else 'JST',xm[j]/60,round(float(L),2)))
    out.sort(key=lambda t:-t[0]); return out
o=best(z); print('最高',*o[:10],sep='\n '); h={}
for r in o: h.setdefault((r[1],int(r[2]//2*2)),r)
print('入口の時間帯ごとの最高',{k:(v[0],v[3],v[4]) for k,v in sorted(h.items(),key=lambda t:-t[1][0])[:10]})
rng=np.random.default_rng(1); print('損益を並べ替えたときの最高(12回)',[best(rng.permutation(z*s)*s if False else rng.permutation(z))[0][0] for _ in range(12)])
