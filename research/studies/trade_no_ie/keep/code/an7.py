import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('tm2.py').read().split("print('--G greedy')")[0])
    src=open('an5.py').read().split("fomc=")[0]; exec(src)
NY='America/New_York'
US={dt.date(2026,*q) for q in[(1,1),(1,19),(2,16),(5,25),(6,19),(7,3),(9,7),(11,26),(12,25)]}
nxt=lambda t:cal[cal.index(t)+1] if t in cal else min(c for c in cal if c>t)
cmp('AUDUSD+.45 = US hol',D('AUD/USD','buy',.4,.5),US)
Bb=D('USD/JPY','buy',.58,.7);Bs=D('USD/JPY','sell',.58,.7)
lastFri=lf
pc=S['NASDAQ100'].c.pct_change().shift(1)*100
for th in(1.8,2.0,2.2,2.4):
    up={t for t in C if pc.get(t,0)>th};dn={t for t in C if pc.get(t,0)<-th}
    cmp(f'\n.63 SELL = JP|US hol|lastFri|NAS>{th}',Bs,(JP&set(C))|US|lastFri|up); cmp(f'.63 BUY = after US hol|T-3|NAS<-{th}',Bb,{nxt(t) for t in US}|{bd[m][-3] for m in mon}|dn)
print()
uj=lambda A,dr:z[(z.pair=='USD/JPY')&(z.dir==dr)&z.r.between(.58,.7)&z.date.isin(A)]
def search(n,p,y,step=30,cost=2.2):
    y=y.reset_index(drop=True); m=100 if 'JPY' in p else 1e4
    for tz in('Asia/Tokyo','America/New_York'):
        g=np.arange(-600,1500,step);M=np.array([at(p,d,tz,g) for d in y.date])*m;sg=np.where(y.dir=='buy',1,-1)[:,None];r=[]
        for i in range(len(g)):
            e=np.abs(sg*(M[:,i+1:]-M[:,[i]])-y.pips.values[:,None]-cost); h=(e<.9).sum(0)
            r+=[(int(h[j]),g[i]/60,g[i+1+j]/60) for j in range(len(h))]
        r.sort(reverse=True);print(n,tz,len(y),r[:3])
search('JP hol sell','USDJPY',uj(JP,'sell'));search('US hol sell','USDJPY',uj(US,'sell'));search('last Fri sell','USDJPY',uj(lastFri,'sell'))
search('after US hol buy','USDJPY',uj({nxt(t) for t in US},'buy'));search('T-3 buy','USDJPY',uj({bd[m][-3] for m in mon},'buy'))
up={t for t in C if pc.get(t,0)>1.9};dn={t for t in C if pc.get(t,0)<-1.9}
search('NAS fade sell','USDJPY',uj(up,'sell'));search('NAS fade buy','USDJPY',uj(dn,'buy'))
a=z[z.fam.str.startswith('A')]; search('last Wed .31','USDJPY',a[a.date.isin([dt.date(2026,1,28),dt.date(2026,2,25),dt.date(2026,4,29),dt.date(2026,5,27),dt.date(2026,7,29)])]);print(a[a.date==dt.date(2026,2,25)][['pips']])
for n,p,k,e0,x0 in(('C','EURUSD','C',60,420),('C','GBPUSD','C',60,420),('D','GBPUSD','D',300,660),('F','EURUSD','F',600,660),('F','GBPUSD','F',600,660),('J','GBPUSD','J',0,180),('H','USDJPY','H',-300,960)):
    fine(n,p,z[z.fam.str.startswith(k)&(z.pair==p[:3]+'/'+p[3:])&(z.r>.08)],NY,e0,x0,3)
# F trigger with intraday
import warnings;warnings.simplefilter('ignore')
R=[]
days=[t for t in C if t<=END]
for p in('EURUSD','GBPUSD'):
    A=T0=D(p[:3]+'/'+p[3:],'sell',.22 if p[0]=='G' else .25,.3); y=np.array([t in A for t in days])
    f={}
    for nm,a,b in(('prev 10-11→today 10',-840,600),('since 17prev',-420,600),('since 03',180,600),('since 08',480,600),('08-09',480,540),('09-10',540,600),('09:30-10',570,600),('3d',-840-2*1440,600),('5d',-840-6*1440,600),('0830-10',510,600),('10d',-13*1440,600),('20d',-28*1440,600)):
        f[nm]=np.array([(lambda v:(v[1]/v[0]-1)*1e4)(at(p,d_,NY,[a,b])) for d_ in days])
    v=[]
    for nm in f:
        k=np.isfinite(f[nm]); a=roc_auc_score(y[k],f[nm][k]); v.append((round(a,2),nm,round(np.nanmedian(f[nm][y]),1),round(np.nanmin(f[nm][y]),1),round(np.nanmax(f[nm][y]),1),round(np.nanmedian(f[nm][~y]),1)))
    print(p,y.sum(),len(y),sorted(v,key=lambda q:-abs(q[0]-.5)))
print('F by biz from end',sorted(__import__('collections').Counter(bd[t.month].index(t)-len(bd[t.month]) for t in D('EUR/USD','sell',.25,.3)).items()))
