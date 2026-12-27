"""Hour-by-hour account with lots fixed at entry from the equity of that moment (as live); half = lots x0.5 while floating equity is >= th below its peak."""
import io,contextlib,sys,pickle
src=open('ubmtm.py').read().split("print(M.dir.unique())")[0]; exec(src); yr=9.34
from concurrent.futures import ProcessPoolExecutor
G5=M.s.isin(['G1','G2','G3','G4','G5']).values; T=[[] for _ in range(n)]
for w,D,val in((0,U,vu),(1,M,vn)):
    for r,g in zip(D.itertuples(),np.zeros(len(D)) if w==0 else G5):
        i=G.searchsorted(r.t); j=min(G.searchsorted(r.et),n-1); f,p=val(r); k=.01 if w==0 else (.5 if g else 1.); T[i].append((w,j,np.nan_to_num(f(i,j))*k if j>i else np.zeros(0),p*k))
def sim(c):
    nm,a,b,ha,hb,th=c; cash=1.; pk=1.; act=[]; eq=np.empty(n); eqv=1.; nh=[0,0]; nt=[0,0]; close=[[] for _ in range(n)]
    for i in range(n):
        for w,j,f,p in T[i]:
            m=(a,b)[w]
            if not m: continue
            h=(ha,hb)[w] and eqv<=pk*(1-th); nt[w]+=1; nh[w]+=h; s=m*eqv*(.5 if h else 1); close[j].append(s*p)
            if len(f): act.append((i,j,f,s))
        cash+=sum(close[i]); act=[x for x in act if x[1]>i]; eqv=cash+sum(x[3]*x[2][i-x[0]] for x in act); eq[i]=eqv; pk=max(pk,eqv)
    P=np.maximum.accumulate(np.maximum(eq,1)); dd=1-eq/P; hi=np.where(eq>=P-1e-12)[0]; d=pd.Series(eq,G); d=d[d.index<B]; y=d.resample('YE').last().pct_change(fill_method=None)
    q=eq[np.searchsorted(G,pd.Timestamp('2022-01-01'))]
    return nm,round((eq[-1]**(1/yr)-1)*100),round(dd.max()*100,1),str(G[dd.argmax()])[:10],round(np.diff(np.r_[hi,n-3600]).max()/24),round(eq[-1],1),[round(100*k/max(t,1)) for k,t in zip(nh,nt)],round((q**(1/4.5)-1)*100),round(((eq[-1]/q)**(1/4.83)-1)*100),round((eq[-1]**(1/yr)-1)/dd.max(),2)
C=[('自分だけ 半分なし',1,0,0,0,.1),('自分だけ 半分あり',1,0,1,0,.1),('家だけ なし',0,1,0,0,.1),('家だけ あり',0,1,0,1,.1),
('合算 どちらもなし',1,1,0,0,.1),('合算 自分だけ半分',1,1,1,0,.1),('合算 両方半分',1,1,1,1,.1),('合算 家だけ半分',1,1,0,1,.1),
('合算 両方15%',1,1,1,1,.15),('合算 自分10 家x.8',1,.8,1,0,.1),('家x1.5 なし',0,1.5,0,0,.1),('家x1.5 あり',0,1.5,0,1,.1)]
if __name__=='__main__':
    print('名前 年利 DD含み いつ 最長日 倍 半分だった% 前半年利 後半年利 年利/DD')
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(sim,C): print(*r)
