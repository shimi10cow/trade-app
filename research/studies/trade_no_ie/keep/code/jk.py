from cl import *
import itertools
CU=['USD','JPY','EUR','GBP','AUD','CHF']; LEG={'USD':None,'JPY':('USD/JPY',-1),'EUR':('EUR/USD',1),'GBP':('GBP/USD',1),'AUD':('AUD/USD',1),'CHF':('USD/CHF',-1)}
def vals(ct):
    tz,h=CT[ct]; o={}
    for k,v in LEG.items(): o[k]=0 if v is None else v[1]*np.log(cser(v[0],tz,h))
    return o
TT={'J':(ds('J'),set(C),'GBP',-1),'K1':(ds('K1'),set(C),'JPY',1),'K1木':(ds('K1'),{x for x in C if x.weekday()<4},'JPY',1),'K2':(ds('K2'),set(C),'EUR',1)}
O=(ds('O') if len(ds('O')) else F4); TT['O']=(O,set(C),None,0); TT['O木金']=(O,{x for x in C if x.weekday() in(3,4)},None,0); TT['O木']=(O,{x for x in C if x.weekday()==3},None,0); TT['M']=(ds('M'),set(C),None,0)
def job(ct):
    X=vals(ct); out={k:[] for k in TT}
    for cur in CU:
        ot=[c for c in CU if c!=cur]; P={c:X[cur]-X[c] for c in ot}
        for n in(1,2,3,4,5):
          for w in(20,40,60,90):
            for sh in(0,1):
              Z={c:P[c].diff(n)/(P[c].diff().rolling(w,min_periods=20).std().shift(sh)*n**.5) for c in ot}; Z2={c:P[c].diff(n)/P[c].diff(n).rolling(w,min_periods=20).std().shift(sh) for c in ot}
              for zn,ZZ in(('√n',Z),('n日σ',Z2)):
                for k in(1,3,4,5):
                  for cb in itertools.combinations(ot,k):
                    v=sum(ZZ[c] for c in cb)/k; x=v.shift(1).reindex(Ci).values
                    for t,(a,b,cu,sg) in TT.items():
                        if cu and cu!=cur: continue
                        y,bb=YB[t]; 
                        for s in((sg,) if sg else (1,-1)):
                            q=np.where(np.isnan(x),-9e9,s*x); 
                            for th in np.unique(np.r_[np.quantile(q[y&bb],[0,.02,.04,.08,.12,.2]),1.0,1.5,2.0]):
                                if th<-1e8: continue
                                f=(q>=th)&bb; tp=int((f&y).sum()); known=int((y&bb&~np.isnan(x)).sum()); out[t].append((round(2*tp/(f.sum()+known),3),tp,int(f.sum()),known,ct,cur,'/'.join(cb),f'{n}日',f'σ{w}{"前" if sh else ""}',zn,round(float(s*th),2)))
    return {t:sorted(v,key=lambda r:-r[0])[:5] for t,v in out.items()}
ca=np.array(C); YB={t:(np.array([c in a for c in C]),np.array([c in b for c in C])) for t,(a,b,_,_) in TT.items()}
if __name__=='__main__':
    with Pool(4) as P: R=P.map(job,['NY16','NY17','UTC22','JST31','LDN17','LDN16','CET24','NY24'],chunksize=1)
    for t in TT: v=sorted(sum((r[t] for r in R),[]),key=lambda r:-r[0]); print(t,*v[:6],sep='\n  ')
