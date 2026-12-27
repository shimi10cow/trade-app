from uni import M1,DY
import pandas as pd,numpy as np,datetime as dt
A=pd.read_pickle('w25/final.pkl'); L1=dt.date(2026,12,10); d=M1['NASDAQ100']; C=[x for x in DY['EUR/USD'].index if dt.date(2025,1,1)<=x<=L1]
import trig
hol=set(getattr(trig,'USH',[]))
def closes(tz,h):
    k=(d.index.tz_convert(tz)-pd.Timedelta(minutes=1)); q=d[(k.hour+k.minute/60<h)&(k.hour+k.minute/60>=0)]; t=q.index.tz_convert(tz)-pd.Timedelta(minutes=1); g=q.close.groupby(t.date).last(); g=g[[x.weekday()<5 for x in g.index]]; return g
S={'NY16:00':closes('America/New_York',16),'NY17:00':DY['NASDAQ100'].c}
S['NY16:00祝日抜き']=S['NY16:00'][[x not in hol for x in S['NY16:00'].index]]; S['NY17:00祝日抜き']=S['NY17:00'][[x not in hol for x in S['NY17:00'].index]]
print({k:(len(v),str(v.index[0])) for k,v in S.items()},len(hol))
lag=lambda s:s.reindex(sorted(set(s.index)|set(C))).ffill().shift(1).reindex(C) if False else pd.Series([s.values[np.searchsorted(s.index.values,x)-1] for x in C],C)
mon={}; [mon.setdefault((x.year,x.month),[]).append(x) for x in C]; T3={v[-3] for k,v in mon.items() if k!=(2026,12)}
norm=[x for x in C if x not in T3 and not(x.month==12 and x.day>=15)]
au={r.date for r in A[(A.strategy=='F')&(A.pair=='AUD/USD')].itertuples()}&set(norm); Ld=set(A[A.strategy=='L'].date); Nd=set(A[A.strategy=='N'].date); l25=[x for x in C if x.day>=25]
sc=lambda f,a:(round(2*len(f&a)/(len(f)+len(a)),3),len(f&a),len(f),len(a)); out={'F':[],'L':[],'N':[]}
for k,s in S.items():
    if len(s)<40: continue
    for n in range(10,31):
        lo=lag((s/s.rolling(n).min()-1)*100); lp=lag((s/s.shift(1).rolling(n).min()-1)*100)
        for e in(0,.05,.1,.2,.3): out['F'].append((*sc({x for x in norm if lo[x]<=e},au),k,f'{n}日安値+{e}%'))
    for n in(5,10,15,20,25,30,40,50,60,75):
        hi=lag((s/s.rolling(n).max()-1)*100)
        for e in(0,.05,.1,.2,.3,.5): out['L'].append((*sc({x for x in l25 if hi[x]>=-e},Ld),k,f'{n}日高値-{e}%'))
    ch=lag(s.pct_change(5)*100); c4=lag(s.pct_change(4)*100)
    for th in np.arange(4.5,6.6,.1): out['N'].append((*sc({x for x in C if ch[x]<=-th},Nd),k,f'5日-{th:.1f}%')); out['N'].append((*sc({x for x in C if c4[x]<=-th},Nd),k,f'4日-{th:.1f}%'))
for n,v in out.items(): v.sort(key=lambda r:-r[0]); print(n,*v[:7],sep='\n  ')
for nm,s,n,a,b in(('F',S['NY16:00'],20,au,norm),('F17',S['NY17:00'],20,au,norm),('L',S['NY17:00'],20,Ld,l25)):
    z=lag((s/(s.rolling(n).min() if nm[0]=='F' else s.rolling(n).max())-1)*100); sel={x for x in b if (z[x]<=.05 if nm[0]=='F' else z[x]>=-.07)}; print(nm,'空振り',[(str(x),round(z[x],2)) for x in sorted(sel-a)],'条件外',[(str(x),round(z[x],2)) for x in sorted(a-sel)])
# NASDAQ leg of H: entry/exit
g=[r for r in A[(A.strategy=='H')&(A.pair=='NASDAQ100')].itertuples()]
uj=DY['USD/JPY'].c; cl=d.close; at=lambda t:cl.values[np.searchsorted(cl.index.as_unit('ns').asi8,t.value,side='right')-1]
def T_(x,tz,m): return (pd.Timestamp(x)+pd.Timedelta(minutes=int(m)%1440,days=int(m)//1440)).tz_localize(tz).tz_convert('UTC')-pd.Timedelta(minutes=1)
res=[]
for et,em in [('Asia/Tokyo',h) for h in(420,430,450,480,510,540)]+[('America/New_York',-360),('America/New_York',-300)]:
    e=[at(T_(r.date,et,em)) for r in g]
    for xt in('Asia/Tokyo','America/New_York'):
        for xm in range(480,2000,30):
            x=[at(T_(r.date,xt,xm)) for r in g]; y=[(1 if r.dir=='buy' else -1)*(b-a)-r.pl/r.lot/uj.get(r.date) for r,a,b in zip(g,e,x)]; res.append((sum(abs(q-3)<15 for q in y),round(float(np.median(np.abs(np.array(y)-3))),1),et[-5:],em/60,xt[-5:],xm/60))
res.sort(key=lambda r:(-r[0],r[1])); print('H NASDAQ',len(g),*res[:8],sep='\n  ')
