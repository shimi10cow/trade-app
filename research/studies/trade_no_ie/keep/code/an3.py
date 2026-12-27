from an2 import *
import datetime as dt
ff=lambda p:S[p].c.reindex(cal).ffill()
uj=ff('USD/JPY'); ug=ff('GBP/USD'); uc=ff('USD/CHF'); ua=ff('AUD/USD')
def pips(r):
    q=r.pair[-3:]; x=r.date; J=uj.get(x)
    conv={'JPY':1,'USD':J,'CHF':J/uc.get(x,.8) if J else None,'GBP':J*ug.get(x,1.3) if J else None,'AUD':J*ua.get(x,.7) if J else None}.get(q)
    if r.pair=='NASDAQ100': return r.pl/r.lot/J  # pts x contract size
    return r.pl/(r.lot*1e5*conv)*(100 if q=='JPY' else 1e4)
x=d[d.lot.notna()&d.pl.notna()].copy(); x['pips']=x.apply(pips,axis=1)
x['atr']=[FT[p].atr.get(t,np.nan) if p in FT else np.nan for p,t in zip(x.pair,x.date)]
x.to_pickle('work/x.pkl')
B={('USD/JPY','buy'):[(.08,.12),(.17,.22),(.29,.34),(.58,.7)],('USD/JPY','sell'):[(.08,.12),(.17,.22),(.29,.34),(.58,.7)],('EUR/USD','sell'):[(.05,.08),(.08,.12),(.17,.22),(.25,.3)],('GBP/USD','sell'):[(.03,.07),(.08,.108),(.108,.13),(.17,.22),(.22,.26)],('AUD/USD','sell'):[(.07,.095),(.095,.12),(.17,.208),(.208,.25)],('GBP/USD','buy'):[(.03,.07),(.08,.108)],('AUD/USD','buy'):[(.07,.095),(.095,.12),(.17,.208),(.4,.5)],('USD/CHF','sell'):[(.05,.07),(.08,.12),(.17,.22),(.29,.34)],('USD/CHF','buy'):[(.07,.09),(.09,.12),(.17,.22)],('EUR/JPY','buy'):[(.12,.16)],('EUR/JPY','sell'):[(.12,.16),(.17,.22)],('NASDAQ100','buy'):[(.1,.3)],('NASDAQ100','sell'):[(.1,.3)]}
for (p,s),bs in B.items():
    for a,b in bs:
        y=x[(x.pair==p)&(x.dir==s)&(x.r>=a)&(x.r<b)]
        if len(y)<3: continue
        v=np.sort(y.pips.values); w=v[v>0];l=v[v<=0]
        print(p,s,a,b,'n',len(y),'win%.2f'%(len(w)/len(v)),'PL',int(y.pl.sum()),'avg',v.mean().round(1),'PF %.2f'%(w.sum()/max(-l.sum(),1e-9)),'|',' '.join(f'{q:.0f}' for q in v))
