from c3 import *; import warnings; warnings.simplefilter('ignore')
A=pickle.load(open('w25/lab.pkl','rb')); D0,D1=dt.date(2025,2,28),dt.date(2025,3,31); days=[d for d in C if D0<=d<=D1]
from chk0 import R,mdl
R['A3']=('JST',570,595)
tr=lambda p:pd.concat([DY[p].h-DY[p].l,(DY[p].h-DY[p].c.shift()).abs(),(DY[p].l-DY[p].c.shift()).abs()],axis=1).max(axis=1); atr=lambda p,w=14:tr(p).rolling(w).mean()
sh=lambda s:s.shift(1); n=DY['NASDAQ100'].c; na=sh(n.pct_change()*100); nA=sh(n.diff()/atr('NASDAQ100')); nz=sh((n-n.rolling(20).mean())/n.rolling(20).std()); n5=sh(n.pct_change(5)*100)
u=DY['USD/JPY'].c; u5=sh(u.pct_change(5)*100); g1=sh(DY['GBP/USD'].c.pct_change()*100); eg=sh(DY['EUR/GBP'].c.pct_change()*100); eA=sh(DY['EUR/USD'].c.diff()/atr('EUR/USD')); gj=sh(DY['GBP/JPY'].c.diff(3)/atr('GBP/JPY'))
ez=sh(sum(DY[p].c.pct_change(3)/DY[p].c.pct_change().rolling(20).std() for p in('EUR/USD','EUR/GBP','EUR/JPY','EUR/AUD'))/4)
gx=gb((10,15,20,25)); lw={max(d for d in bd[k] if d.weekday()==2) for k in YM}; O={}
def add(d,s,*q): 
    for p,x in q: O[(d,p,x,s)]=1
for d in days:
    v=lambda s:s.get(d,0); i=d.weekday(); mup=None
    if d in gx: add(d,'A',(UJ:='USD/JPY','buy'))
    elif d in lw: add(d,'A2',('USD/JPY','buy'))
    elif i==4 and any((d+dt.timedelta(k)).day%5==0 for k in(3,4)) and v(u5)<0: add(d,'A3',('USD/JPY','buy'))
    if d in gb((20,25))|T(-1): add(d,'B',('USD/JPY','sell'))
    if d in fri: add(d,'C',('EUR/USD','sell'),('GBP/USD','sell'))
    if d in T(-1):
        pm=n[[x for x in n.index if (x.year,x.month)<(d.year,d.month)][-1]]; up=n[n.index<d].iloc[-1]>pm; a,b=('buy','sell') if up else('sell','buy'); add(d,'D',('GBP/USD',a),('AUD/USD',a),('USD/CHF',b)); 
        if up: add(d,'N2',('GBP/USD','buy'),('AUD/USD','buy'),('USD/CHF','sell'),('EUR/GBP','sell'))
    if d in T(-2) and i!=4: add(d,'E',('USD/CHF','sell'))
    if d in T(-3): add(d,'F',('EUR/USD','sell'),('GBP/USD','sell')); add(d,'G4',('USD/JPY','buy'))
    elif v(nz)<=-1.49: add(d,'F',('EUR/USD','sell'),('GBP/USD','sell'),('AUD/USD','sell'))
    elif i in(3,4) and v(eA)<=-1: add(d,'F',('EUR/USD','sell'))
    if d in JPH|USH: add(d,'G1',('USD/JPY','sell'))
    if d in aft: add(d,'G2',('USD/JPY','buy'))
    if d in lastFri: add(d,'G3',('USD/JPY','sell'))
    if d in USH: add(d,'G6',('AUD/USD','buy'))
    if v(nA)>=.9 and d not in JPH|USH|lastFri: add(d,'G5',('USD/JPY','sell'))
    if v(nA)<=-.96 and d not in aft: add(d,'G5',('USD/JPY','buy'))
    if abs(v(na))>=2.1: x='sell' if v(na)>0 else 'buy'; add(d,'H',('NASDAQ100',x),('USD/JPY',x),('USD/CHF',x))
    if v(g1)<=-.37 and v(eg)>0: add(d,'J',('GBP/USD','sell'))
    if i<4 and v(gj)<=-1.56: add(d,'K1',('EUR/JPY','buy'))
    if v(ez)>=1.75: add(d,'K2',('EUR/JPY','sell'))
    if d.day>=25 and v(nz)>=1.39: add(d,'L',('GBP/JPY','buy'))
    if v(n5)<=-5.1: add(d,'N',('GBP/USD','sell'),('AUD/USD','sell'))
F=pd.read_pickle('w25/F_all.pkl') if 0 else None
# S rule: compute here
for p in [q for q in M1 if q!='NASDAQ100']:
    off=np.arange(12*60,1441,60); V=px(p,days,'JST',off)
    for k,d in enumerate(days):
        if d.weekday() not in(1,2,3): continue
        for h in range(15,24):
            m=(V[k,h-12]-V[k,h-15])/(atr(p).shift(1).get(d)*mult(p))
            if abs(m)>=.9: add(d,'S',(p,'sell' if m<0 else 'buy')) if 0 else add(d,'S',(p,'buy' if m>0 else 'sell')); break
g=A[(A.date>=D0)&(A.date<=D1)&A.pair.notna()]; act={(r.date,r.pair,r.dir,r.strategy):r for r in g.itertuples()}; tol={}
hit=[k for k in O if k in act]; fp=[k for k in O if k not in act]; fn=[k for k in act if k not in O]
print('actual',len(act),len(g),'pred',len(O),'hit',len(hit))
fmtk=lambda k:f"{S_(k[0])} {k[1]} {k[2]} [{k[3]}]"
print('predicted but none',*map(fmtk,fp),sep='\n  '); print('actual but unpredicted',*[fmtk(k)+f" r={act[k].r:.3f} pips={act[k].pips:.1f}" for k in fn],sep='\n  ')
import collections; print(collections.Counter(k[3] for k in act),'\nhit',collections.Counter(k[3] for k in hit))
for s,(tz,a,b) in R.items():
    y=g[(g.strategy==s)&g.pips.notna()&(g.pair!='NASDAQ100')]
    if len(y) and s!='S':
        o,_=mdl(y,tz,a,b)
        if s=='A':
            k=np.array([d.weekday()==0 for d in y.date]); 
            if k.any(): o[k]=mdl(y[k],'JST',430,590)[0]
        print(s,[(S_(d)[3:8],p[:7],round(float(m),1),round(float(q),1)) for d,p,m,q in zip(y.date,y.pair,o,y.pips)])
print('ctx',[(S_(d),round(na.get(d,0),2),'nz',round(nz.get(d,0),2),'nA',round(nA.get(d,0),2),'n5',round(n5.get(d,0),1),'ez',round(ez.get(d,0),2),'gj',round(gj.get(d,0),2),'g1',round(g1.get(d,0),2)) for d in days],sep='\n')
