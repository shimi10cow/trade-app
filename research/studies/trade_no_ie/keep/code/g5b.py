import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('g5.py').read())
G=A[A.strategy=='G5'].copy(); mv=G.date.isin({dt.date(2025,4,25),dt.date(2026,4,27),dt.date(2025,12,26)})&(G.dir=='buy'); G=G[~mv]; G=G[G.date!=dt.date(2025,12,31)]
X_={s:set(G[G.dir==s].date) for s in('buy','sell')}; print({k:len(v) for k,v in X_.items()})
L1=dt.date(2026,12,10); ex={'sell':bank|USH|lastFri,'buy':aft|bank|USH}
print('buy on excluded',[S_(d) for d in X_['buy'] if d in ex['buy']],'sell',[S_(d) for d in X_['sell'] if d in ex['sell']])
F={}
for p in M1:
    c=DY[p].c; r=c.pct_change()*100; a_=atr(p); q=p.replace('/','')
    F[q+' 1d%']=r.shift(1); F[q+' 1d/ATR14']=(c.diff()/a_).shift(1); F[q+' 1d/ATR前日']=(c.diff()/a_.shift(1)).shift(1); F[q+' 1dσ20']=(r/r.rolling(20).std()).shift(1); F[q+' 1dσ60']=(r/r.rolling(60).std()).shift(1); F[q+' 1dσ20前']=(r/r.rolling(20).std().shift(1)).shift(1)
    F[q+' body%']=((DY[p].c/DY[p].o-1)*100).shift(1); F[q+' bodyATR']=((DY[p].c-DY[p].o)/a_).shift(1)
    for k in(2,3,5,10): F[q+f' {k}d%']=(c.pct_change(k)*100).shift(1); F[q+f' {k}dATR']=(c.diff(k)/a_).shift(1)
    F[q+' z20']=((c-c.rolling(20).mean())/c.rolling(20).std()).shift(1)
if __name__=='__main__':
  for s in('buy','sell'):
    days_=[d for d in C if d<=L1 and d not in ex[s]]; X=X_[s]&set(days_); y=np.array([d in X for d in days_]); yr=np.array([d.year for d in days_]); wd=np.array([d.weekday() for d in days_]); R=[]
    for k,z in F.items():
        v=z.reindex(days_).values.astype(float)
        for sg in(1,-1):
            for t in np.unique(v[y&~np.isnan(v)]):
                f=np.nan_to_num(v*sg,nan=-9e9)>=t*sg; h=(f&y).sum(); R.append((round(2*h/(f.sum()+y.sum()),3),k,'>=' if sg>0 else '<=',round(float(t),2),int(h),int(f.sum()),tuple((int((f&y&(yr==q)).sum()),int((f&(yr==q)).sum()),int((y&(yr==q)).sum())) for q in(2025,2026))))
    R.sort(reverse=True); print('==',s,'n',y.sum()); seen=set(); n=0
    for r in R:
        if r[1] in seen: continue
        seen.add(r[1]); print(r); n+=1
        if n>=9: break
    na_=F['NASDAQ100 1d%']; nt=F['NASDAQ100 1d/ATR14']; nsg=F['NASDAQ100 1dσ20']
    print(*[f"{S_(d)}{'●' if d in X else '　'} %{na_[d]:.2f} atr{nt[d]:.2f} σ{nsg[d]:.2f} UJ1d{F['USDJPY 1d%'][d]:.2f}{' T3' if d in S3 else ''}{' ME' if d in T(-1) else ''}{' T2' if d in T(-2) else ''}{' 五十' if d in gb((10,15,20,25)) else ''}{' A2' if d.weekday()==2 and d in T(-3)|T(-2)|T(-1) else ''}{' 20/25' if d in gb((20,25)) else ''}" for d in days_ if d in X or (nt[d]*(1 if s=='sell' else -1)>=.85)],sep='\n')
