import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h1.py').read())
s=g.s.values; b=g.day_start_balance.values; z=g.pl.values/b*1e4  # bp of balance
lot=g.lot.values; u=g.uj.values
def grid(tz,ms,dd=0):
    t=np.array([[T(x+dt.timedelta(dd),tz,m).as_unit('ns').value for m in ms] for x in g.date]); return c[np.searchsorted(ix,t-60*10**9,side='right')-1]
ea=np.arange(-600,-180,5); W={'NY':grid('America/New_York',ea),'JST':grid('Asia/Tokyo',np.arange(330,570,5))}; lab={'NY':ea,'JST':np.arange(330,570,5)}
xa=np.arange(840,1300,5); X=grid('America/New_York',xa); xj=np.arange(1560,2000,5); XJ=grid('Asia/Tokyo',xj)
FF={'残高×%':np.ones(len(g)),'残高×%×ドル円':u/155,'表示ロット×%':lot/(b*.2/1e6),'表示ロット×%×ドル円':lot/(b*.2/1e6)*u/155}
o=[]
for fn,F in FF.items():
  for en,E in W.items():
    for i,a in enumerate(lab[en]):
      for xn,xx,xl in(('NY',X,xa),('JST',XJ,xj)):
        R_=s[:,None]*(xx/E[:,[i]]-1)*1e4*F[:,None]
        for L in np.arange(.6,.96,.01):
          for cst in(0,.8,1.6):
            e=np.abs(L*R_-cst-z[:,None]); n=(e<np.maximum(2.5,.04*np.abs(z))[:,None]).sum(0); j=int(np.argmax(n)); o.append((int(n[j]),round(float(np.median(e[:,j])),2),en,round(a/60,2),xn,round(xl[j]/60,2),fn,round(float(L),2),cst))
o.sort(key=lambda t:(-t[0],t[1])); seen=set(); k=0
for r in o:
    q=(r[2],r[3],r[4],r[5],r[6])
    if q in seen: continue
    seen.add(q); print(r); k+=1
    if k>=14: break
r=o[0]; E=W[r[2]][:,[round(v/60,2) for v in lab[r[2]]].index(r[3])]; xx,xl=(X,xa) if r[4]=='NY' else (XJ,xj); m=r[7]*s*(xx[:,[round(v/60,2) for v in xl].index(r[5])]/E-1)*1e4*FF[r[6]]-r[8]
print('bp 実際/計算'); print([(str(d)[2:],'月火水木金'[d.weekday()],'夏' if su else '冬',round(p,1),round(q,1)) for d,su,p,q in zip(g.date,summer,z,m)])
