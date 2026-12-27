# trigger definition search: close-close vs body, day boundary, normaliser
from trig import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); T3=T(-3)
def bars(p,b):
    s=M1[p]; i=s.index.tz_localize('UTC') if s.index.tz is None else s.index
    tz,h={'NY17':('America/New_York',7),'NY16':('America/New_York',8),'UTC':('UTC',0),'JST8':('Asia/Tokyo',-8),'CASH':('America/New_York',0)}[b]
    l=i.tz_convert(tz)
    if b=='CASH': m=l.hour*60+l.minute; k=(m>=570)&(m<960); s=s[k]; l=l[k]
    k=(l.tz_localize(None)+pd.Timedelta(hours=h)).date; g=s.groupby(k); d=pd.DataFrame(dict(o=g.open.first(),h=g.high.max(),l=g.low.min(),c=g.close.last(),n=g.size())); d=d[d.n>(200 if b=='CASH' else 400)]; return d[[x.weekday()<5 for x in d.index]]
f_=lambda n,p=None,s=None:set(A[(A.strategy==n)&((A.pair==p) if p else True)&((A.dir==s) if s else True)].date)
hol=JPH|USH|lastFri
JB=[('G5売','NASDAQ100',f_('G5',UJ,'sell'),hol,1),('G5買','NASDAQ100',f_('G5',UJ,'buy'),aft|T3,-1),('H売','NASDAQ100',f_('H','NASDAQ100','sell'),set(),1),('H買','NASDAQ100',f_('H','NASDAQ100','buy'),set(),-1),
('F豪ドル','NASDAQ100',f_('F','AUD/USD'),T3,-1),('Fポンド','NASDAQ100',f_('F','GBP/USD'),T3,-1),('Fユーロ','NASDAQ100',f_('F','EUR/USD'),T3,-1),('N','NASDAQ100',f_('N','GBP/USD'),set(),-1),
('J','GBP/USD',f_('J'),set(),-1),('K1 EJ','EUR/JPY',f_('K1'),{d for d in C if d.weekday()==4},-1),('K1 GJ','GBP/JPY',f_('K1'),{d for d in C if d.weekday()==4},-1),('K2 EJ','EUR/JPY',f_('K2'),set(),1),('K2 EU','EUR/USD',f_('K2'),set(),1),('M','EUR/USD',f_('M','EUR/USD'),set(),-1),('A3',UJ,f_('A3'),{d for d in C if d.weekday()!=4 or d in gb((10,15,20,25))},-1)]
def go(a):
    n,p,X,exc,sg=a; days=[d for d in C if not GAP(d) and d<=L_ and d not in exc]; y=np.array([d in X for d in days]); yr=np.array([d.year for d in days]); R=[]
    for b in('NY17','NY16','UTC','JST8')+(('CASH',) if p=='NASDAQ100' else ()):
        d=bars(p,b); c,o=d.c,d.o; pc=c.shift(1); t=pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1); r=c.pct_change(); S={}
        base={'前日比':c-pc,'実体':c-o}
        for k in(2,3,4,5,10): base[f'{k}日変化']=c-c.shift(k)
        for w in(5,10,20,25,50): base[f'MA{w}乖離']=c-c.rolling(w).mean()
        for m in(3,5,10,20): base[f'{m}日高値から' if sg<0 else f'{m}日安値から']=c-(d.h.rolling(m).max() if sg<0 else d.l.rolling(m).min())
        for k,v in base.items():
            S[k+'/%']=v/c*100
            for w in(5,14,20): S[f'{k}/ATR{w}']=v/t.rolling(w).mean()
            S[k+'/SD20']=v/(c.rolling(20).std() if 'MA' in k else r.rolling(20).std()*c)
        dl=c.diff()
        for w in(2,3,5,7,9,14):
            for nm,fn in(('RSI',lambda x:x.rolling(w).mean()),('RSIw',lambda x:x.ewm(alpha=1/w).mean())): u,v=fn(dl.clip(lower=0)),fn(-dl.clip(upper=0)); S[f'{nm}{w}']=100*u/(u+v)-50
        idx=np.array(list(d.index)); pos=np.searchsorted(idx,days)-1
        for k,v in S.items():
            f=sg*v.values[np.clip(pos,0,None)]; f=np.where(np.isfinite(f),f,-9e9)
            for th in np.unique(f[y]):
                m=f>=th; h=(m&y).sum(); R.append((round(2*h/(m.sum()+y.sum()),3),b,k,round(float(sg*th),2),*[f'{z}:{(m&y&(yr==z)).sum()}/{(m&(yr==z)).sum()}/{(y&(yr==z)).sum()}' for z in(2025,2026)]))
    R.sort(key=lambda q:-q[0]); seen=set(); o=[]
    for q in R:
        if q[1:3] in seen: continue
        seen.add(q[1:3]); o.append(q)
        if len(o)==6: break
    return n,int(y.sum()),o
if __name__=='__main__':
    with Pool(3) as P:
        for n,k,o in P.imap(go,JB,chunksize=1): print('\n##',n,k); [print('  ',*q) for q in o]
