from t3 import *
import holidays,collections
JPH={d for d in holidays.JP(years=[2024,2025,2026])}|{dt.date(y,1,k) for y in(2025,2026) for k in(1,2,3)}; USH=set(holidays.NYSE(years=[2025,2026]))
W=[d.date() for d in pd.bdate_range('2024-12-02','2026-12-31') if (d.month,d.day) not in((1,1),(12,25))]; WS=set(W); ix={d:i for i,d in enumerate(W)}
C=[d for d in W if dt.date(2025,1,2)<=d<=dt.date(2026,12,24)]; GAP=lambda d:False
YM=[(y,m) for y in(2025,2026) for m in range(1,13)]; bd={k:[d for d in W if (d.year,d.month)==k] for k in YM}
def back(t):
    while t.weekday()>4 or t in JPH or t not in WS: t-=dt.timedelta(1)
    return t
gb=lambda L:{back(dt.date(y,m,q)) for y,m in YM for q in L}
def D(p,s,l,h): return set(A[(A.pair==p)&(A.dir==s)&(A.r>=l)&(A.r<h)].date)
lastFri={max(d for d in bd[k] if d.weekday()==4) for k in YM}; fri={d for d in C if d.weekday()==4 and d.day>7}-lastFri
T=lambda k:{bd[q][k] for q in YM}; aft={W[ix[d]+1] if d in ix else min(w for w in W if w>d) for d in USH if d<dt.date(2026,12,20) and d>dt.date(2024,12,31)}|{dt.date(2025,1,2),dt.date(2026,1,2)}
S_=lambda d:str(d)[2:]+d.strftime('%a')
mkd={(d,p,s) for d,p,s in new}
def cmp(n,X,R,p=None,s=None):
    R=set(R)&set(C); 
    for y in(2025,2026):
        x={d for d in X if d.year==y and not GAP(d)}; r={d for d in R if d.year==y and not GAP(d)}; extra=''
        if p and y==2025: g={d for d in R if GAP(d)}; extra=f'gap rule days {len(g)} marker {sum((d,p,s) in mkd for d in g)}'
        miss={d for d in r-x if (d,p,s) not in mkd}
        print(f'[{n}] {y}: traded {len(x)} rule {len(r)} hit {len(x&r)+len((r-x)-miss)} | extra trades',[S_(d) for d in sorted(x-r)],'| no trade',[S_(d) for d in sorted(miss)],extra)
if __name__=='__main__':
    cmp('A gotobi buy',D('USD/JPY','buy',.29,.36),gb((10,15,20,25)),'USD/JPY','buy')
    cmp('B sell',D('USD/JPY','sell',.29,.36),gb((20,25))|T(-1),'USD/JPY','sell')
    cmp('C fri EUR',D('EUR/USD','sell',.0785,.112),fri,'EUR/USD','sell')
    cmp('E CHF T-2',D('USD/CHF','sell',.3,.36),{d for d in T(-2) if d.weekday()!=4},'USD/CHF','sell')
    cmp('D month-end GBP.10',D('GBP/USD','buy',.0785,.112)|{d for d in D('GBP/USD','sell',.0785,.112) if d not in fri},T(-1))
    cmp('G6 AUD+ US hol',D('AUD/USD','buy',.4,.56),USH,'AUD/USD','buy')
    n=DY['NASDAQ100'].c.pct_change().shift(1)*100; q=lambda th:({d for d in C if n.get(d,0)>th},{d for d in C if n.get(d,0)<-th})
    jp=JPH&set(C); Bs=D('USD/JPY','sell',.6,.72);Bb=D('USD/JPY','buy',.6,.72)
    for th in(2.0,2.2): cmp(f'G sell hol|lastFri|NAS>{th}',Bs,jp|USH|lastFri|q(th)[0],'USD/JPY','sell'); cmp(f'G buy aft|T-3|NAS<{th}',Bb,aft|T(-3)|q(th)[1],'USD/JPY','buy')
    H=D('NASDAQ100','buy',.1,.3)|D('NASDAQ100','sell',.1,.3); print('NAS trade day moves',[(S_(d),'B' if d in D('NASDAQ100','buy',.1,.3) else 'S',round(n.get(d,np.nan),2)) for d in sorted(H)]); print('non-traded |ret|>2:',[(S_(d),round(n[d],2)) for d in C if abs(n.get(d,0))>2 and d not in H and not GAP(d)])
    print('\n-- .20 sets, joint time solve')
    I=A[(A.r>.18)&(A.r<.212)&A.pair.ne('NASDAQ100')&A.pips.notna()]
    off=np.arange(-600,2160,30)
    for d,y in I.groupby('date'):
        line=' '.join(f"{r.pair.replace('/','')}{'+' if r.dir=='buy' else '-'}{r.pips:.0f}" for r in y.itertuples()); 
        if d>dt.date(2026,12,10): print(S_(d),line);continue
        R=[]
        Z=[(1 if r.dir=='buy' else -1)*(lambda v:v[None,:]-v[:,None])(px(r.pair,[d],'JST',off)[0])-r.pips for r in y.itertuples()]
        E=np.array([np.minimum(np.abs(z-2.3),20) for z in Z]); e=np.nanmax(E,axis=0) if len(Z)<4 else np.sort(E,axis=0)[-2]; e[np.tril_indices(len(off))]=99; o=np.argsort(e,axis=None)[:3]
        print(S_(d),line,'|',[(fm(int(off[i])),fm(int(off[j])),round(float(e[i,j]),1)) for i,j in(np.unravel_index(k,e.shape) for k in o)])
