import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    s0=open('an7.py').read().split("print()\nuj=")[0]; exec(s0); exec("def search"+open('an7.py').read().split("def search")[1].split("search('JP hol")[0])
z=x[[d<=END for d in x.date]]
a=z[z.fam.str.startswith('A')]; print('Mondays'); search('A mon','USDJPY',a[[d.weekday()==0 for d in a.date]],step=5)
f=z[z.fam.str.startswith('F')&(z.pair=='EUR/USD')]; mar=f[[dt.date(2026,3,8)<=d<=dt.date(2026,3,28) for d in f.date]]; search('F march','EURUSD',mar,step=30,cost=1.5)
g=z[z.fam.str.startswith('F')&(z.pair=='GBP/USD')]; search('F march','GBPUSD',g[[dt.date(2026,3,8)<=d<=dt.date(2026,3,28) for d in g.date]],step=30,cost=2.3)
F=D('EUR/USD','sell',.25,.3); rest={t for t in C if t not in {bd[m][-3] for m in mon}}
y=np.array([t in F for t in C]); print('F T-3 hits',len(F&{bd[m][-3] for m in mon}))
v=[]
for p in S:
    c=S[p].c
    for k in(1,2,3,5,10,20):
        q=((c/c.shift(k)-1).shift(1)*100).reindex(C).values.astype(float); o=np.isfinite(q); v.append((round(roc_auc_score(y[o],q[o]),2),p,k))
        
v.sort(key=lambda q:-abs(q[0]-.5)); print(v[:8])
