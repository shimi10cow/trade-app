import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('an7.py').read().split("print()\nuj=")[0])
F=D('EUR/USD','sell',.25,.3); T3={bd[m][-3] for m in mon}; c=S['NASDAQ100'].c; lastd=dt.date(2026,11,24)
X={f'ret{k}':(c/c.shift(k)-1).shift(1)*100 for k in(1,2,3,5,10,20)}; X|={f'ma{k}':(c/c.rolling(k).mean()-1).shift(1)*100 for k in(5,10,20,50)}; X|={f'ddhi{k}':(c/c.rolling(k).max()-1).shift(1)*100 for k in(5,10,20)}
U=[t for t in C if t<=lastd and t not in T3]; y=np.array([t in F for t in U]); 
for n,s in X.items():
    q=s.reindex(U).values.astype(float); o=np.isfinite(q); a=roc_auc_score(y[o],-q[o]); best=max(((2*((q<=th)&y).sum()/((q<=th).sum()+y.sum())),th) for th in np.unique(q[o])); print(n,round(a,2),'F1 %.2f @ %.2f'%best, 'hit',int(((q<=best[1])&y).sum()),'of',y.sum(),'rule',int((q<=best[1]).sum()))
