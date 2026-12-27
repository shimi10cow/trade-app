from cl import *
g=list(A[(A.strategy=='H')&(A.pair=='NASDAQ100')].itertuples()); d=M1['NASDAQ100']; ix=d.index.as_unit('ns').asi8; c=d.close.values; uj=DY['USD/JPY'].c
def P_(tz,ms):
    t=pd.DatetimeIndex([pd.Timestamp(r.date)+pd.Timedelta(minutes=int(m)) for r in g for m in ms]).tz_localize(tz).tz_convert('UTC')-pd.Timedelta(minutes=1); return c[np.searchsorted(ix,t.as_unit('ns').asi8,side='right')-1].reshape(len(g),len(ms))
s=np.array([1 if r.dir=='buy' else -1 for r in g]); real=np.array([np.floor(r.day_start_balance*.2/1e6*10+1e-9)/10 for r in g]); y=np.array([r.pl/r.lot/uj.get(r.date) for r in g]); print('ロット=残高100万あたり0.2の切り捨て 一致',sum(abs(real[i]-r.lot)<.01 for i,r in enumerate(g)),len(g)); o=[]
G=[('Asia/Tokyo',np.arange(360,2100,15)),('America/New_York',np.arange(-480,1300,15))]; W={k:P_(k,m) for k,m in G}
for e,em in G:
    for i,a in enumerate(em):
        if (e=='Asia/Tokyo' and not 360<=a<=620) or (e!='Asia/Tokyo' and not -480<=a<=-240): continue
        for x,xm in G:
            for j,b in enumerate(xm):
                dv=s*(W[x][:,j]-W[e][:,i])-y; m=np.median(dv); o.append((int((abs(dv-m)<np.maximum(6,.05*abs(y))).sum()),round(float(np.median(abs(dv-m))),1),e[-5:],a/60,x[-5:],b/60,round(float(m),1)))
o.sort(key=lambda t:(-t[0],t[1])); print(*o[:8],sep='\n'); 
b=o[0]; e=[k for k,_ in G if k[-5:]==b[2]][0]; x=[k for k,_ in G if k[-5:]==b[4]][0]; ms=dict(G); v=s*(W[x][:,list(ms[x]).index(int(b[5]*60))]-W[e][:,list(ms[e]).index(int(b[3]*60))]); print([(str(r.date)[2:],r.dir[0],round(a),round(k)) for r,a,k in zip(g,y,v)])
