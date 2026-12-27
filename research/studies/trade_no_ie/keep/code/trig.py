from c3 import *
import warnings; warnings.simplefilter('ignore')
from sklearn.metrics import roc_auc_score
from multiprocessing import Pool
def model(p,s,l,h,tz,a,b,tol=1.6):
    y=A[(A.pair==p)&(A.dir==s)&(A.r>=l)&(A.r<h)&A.pips.notna()]; v=px(p,y.date,tz,[a,b]); e=(1 if s=='buy' else -1)*(v[:,1]-v[:,0])-y.pips.values
    return {d for d,x in zip(y.date,e) if abs(x-2.3)<tol}
UJ='USD/JPY'
jpx=JPH|USH; g5s=model(UJ,"sell",.6,.72,"JST",510,750)-jpx-lastFri; g5b=model(UJ,"buy",.6,.72,"JST",510,750)-aft-T(-3)
T3=T(-3)
J=[('G5 sell 8:30',g5s|{dt.date(2025,8,7)},'JST',510,set()),('G5 buy 8:30',g5b,'JST',510,set()),
('H NAS buy',D('NASDAQ100','buy',.1,.3),'JST',480,set()),('H NAS sell',D('NASDAQ100','sell',.1,.3),'JST',480,set()),
('F EUR short',D('EUR/USD','sell',.23,.36),'LDN',900,T3),('F AUD short',D('AUD/USD','sell',.2125,.3),'LDN',900,T3),
('J GBP short',D('GBP/USD','sell',.112,.165),'NY',0,set()),
('K EURJPY buy',D('EUR/JPY','buy',.112,.165),'NY',660,set()),('K EURJPY sell',D('EUR/JPY','sell',.112,.165),'NY',60,set()),
('L GBPJPY buy',D('GBP/JPY','buy',.112,.165),'LDN',540,set()),
('M EURUSD.07 sell',D('EUR/USD','sell',.04,.0785),'JST',540,set()),('N GBP.05/AUD.09 sell',D('GBP/USD','sell',.04,.0785),'NY',600,set()),
('A Fri extra',{d for d in D(UJ,'buy',.29,.36) if d.weekday()==4 and d not in gb((10,15,20,25))},'JST',-55,{d for d in C if d.weekday()!=4 or d in gb((10,15,20,25))})]
def scan(a):
    n,X,tz,ent,exc=a; days=[d for d in C if not GAP(d) and d<=dt.date(2026,12,10) and d not in exc]; X=X-exc
    y=np.array([d in X for d in days]); R=[]
    LB=[60,120,240,480,720,1440,2880,4320,7200,14400,28800]
    for p in M1:
        v=px(p,days,tz,np.array([ent]+[ent-k for k in LB if k<1440]))
        i0=np.array([ix[d] for d in days]); W0=lambda k:[W[max(0,i-k)] for i in i0]
        cols={f'{k//60}h':v[:,1+j] for j,k in enumerate([k for k in LB if k<1440])}
        for k in(1,2,3,5,10,20): cols[f'{k}d']=px(p,W0(k),tz,[ent])[:,0]
        c=DY[p].c; r=c.pct_change()*100; 
        F={k:(v[:,0]/q-1)*100 for k,q in cols.items()}
        F['prevday']=r.shift(1).reindex(days).values; F['prevday_z20']=(r/r.rolling(20).std().shift(1)).shift(1).reindex(days).values
        for w in(10,20,50): F[f'MA{w}']=(c/c.rolling(w).mean()-1).shift(1).reindex(days).values*100
        F['z20']=((c-c.rolling(20).mean())/c.rolling(20).std()).shift(1).reindex(days).values
        for k,f in F.items():
            o=np.isfinite(f); 
            if y[o].sum()<4: continue
            au=roc_auc_score(y[o],f[o]); s=1 if au>.5 else -1; g=s*f[o]; q=np.unique(np.quantile(g,np.linspace(.3,.995,90))); 
            f1,th=max((2*((g>=t)&y[o]).sum()/((g>=t).sum()+y[o].sum()),t) for t in q); R.append((round(max(au,1-au),3),round(f1,2),p,k,'>=' if s>0 else '<=',round(float(s*th),2),int(((g>=th)&y[o]).sum()),int((g>=th).sum())))
    R.sort(key=lambda q:-q[1]-q[0]); return n,int(y.sum()),len(days),R[:6]
if __name__=='__main__':
    with Pool(4) as P:
        for n,k,N,R in P.imap(scan,J):
            print('\n##',n,'days',k,'/',N); 
            for r in R: print('   AUC',r[0],'F1',r[1],*r[2:6],'hit',r[6],'of rule',r[7])
