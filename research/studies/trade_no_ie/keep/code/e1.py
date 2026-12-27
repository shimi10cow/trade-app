from two import *; import pickle
A=pickle.load(open('w25/lab2.pkl','rb')); L_=dt.date(2026,12,10); d_=lambda *a:dt.date(*a)
c=DY['NASDAQ100'].c; nz=((c-c.rolling(20).mean())/c.rolling(20).std()).shift(1)
FE=A[(A.strategy=='F')&(A.pair=='EUR/USD')]; X=set(FE.date); G=A[(A.strategy=='F')&(A.pair=='GBP/USD')]; T3=T(-3)
exc={d for d in C if d in T3 or nz.get(d,0)<=-1.3 or (d.month==12 and d.day>=15) or d in G[G.date.notna()].date.values}
only={d for d in X if d not in exc}; print('EUR only',[S_(d) for d in sorted(only)])
M=set(A[(A.strategy=='M')&(A.pair=='EUR/USD')].date)
fomc={d_(2025,*x) for x in((1,29),(3,19),(5,7),(6,18),(7,30),(9,17),(10,29),(12,10))}|{d_(2026,*x) for x in((1,28),(3,18),(4,29),(6,17),(7,29),(9,16),(10,28),(12,9))}
nx=lambda S:{W[ix[d]+1] for d in S}; mins={W[ix[d]+15] for d in fomc if d<d_(2026,11,15)}
for n,s in(('FOMC翌日',nx(fomc)),('議事録翌日(3週後)',nx(mins)),('木曜',{d for d in C if d.weekday()==3})):
    s={d for d in s if d in C and d<=L_ and not GAP(d)}; print(n,'日数',len(s),'EUR単独',len(s&only),'F EUR全体',len(s&X),'M',len(s&M))
e=DY['EUR/USD']; at=pd.concat([e.h-e.l,(e.h-e.c.shift()).abs(),(e.l-e.c.shift()).abs()],axis=1).max(axis=1).rolling(14).mean()
F={'1日':(e.c.diff()/at).shift(1),'3日':(e.c.diff(3)/at).shift(1),'5日':(e.c.diff(5)/at).shift(1),'20日':(e.c.diff(20)/at).shift(1),'z20':((e.c-e.c.rolling(20).mean())/e.c.rolling(20).std()).shift(1),'終値位置':((e.c-e.l)/(e.h-e.l)).shift(1)}
v=lambda d:px('EUR/USD',[d],'LDN',[0,480,780,900])[0]
print('day  EUR前日系 / 当日LDN0→15, 8→15, 13→15'); 
for d in sorted(only|M):
    if d>L_: continue
    q=v(d); print(S_(d),'F' if d in only else '-','M' if d in M else '-',{k:round(float(f.get(d,np.nan)),2) for k,f in F.items()},[round(float(q[3]-q[i])) for i in range(3)],'FOMC翌' if d in nx(fomc) else '議事録翌' if d in nx(mins) else '')
# generic scan on eligible days
def mk(X,tz,ent,exc): 
    n,k,N,o=go(('x',X,tz,ent,exc)); return k,N,o
print('EUR-only scan'); [print('  ',*q) for q in mk(only,'LDN',900,exc)[2]]
allx={d for d in X if d not in T3 and not(d.month==12 and d.day>=15)}
R=[]; days=[d for d in C if not GAP(d) and d<=L_ and d not in exc]; y=np.array([d in only for d in days]); FF=feats('LDN',900,days)
for k,f in FF.items():
    for s in(1,-1):
        g=np.where(np.isfinite(f),s*f,-1e9)
        for th in np.unique(g[y]): m=g>=th; h=(m&y).sum(); R.append((round(2*h/(m.sum()+y.sum()),2),k,'>=' if s>0 else '<=',round(float(s*th),2),int(h),int(m.sum())))
R.sort(reverse=True); print(*R[:8],sep='\n')
rng=np.random.default_rng(0); nul=[]
for _ in range(30):
    yy=rng.permutation(y); b=0
    for f in FF.values():
        for s in(1,-1):
            g=np.where(np.isfinite(f),s*f,-1e9)
            for th in np.unique(g[yy]): m=g>=th; h=(m&yy).sum(); b=max(b,2*h/(m.sum()+yy.sum()))
    nul.append(round(b,2))
print('null best F1 max/med',max(nul),np.median(nul))
