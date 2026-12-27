import io,contextlib,datetime as dt
with contextlib.redirect_stdout(io.StringIO()):
    from cl import *; from trig import USH
A=pd.read_pickle('w25/final.pkl'); DX=pd.read_pickle('w25/dx.pkl')['NASDAQ100'].c; r=DX.pct_change(); z=r/r.rolling(60).std().shift(1); v=lambda d:z[z.index<d].iloc[-1]
print('G5 実際に入った日の|z|最小',sorted((round(abs(v(d)),3),str(d)) for d in set(A[A.strategy=='G5'].date))[:5])
Q=set(A[A.strategy=='H'].date); print('H 実際の最小',sorted((round(abs(v(d)),3),str(d)) for d in Q)[:3],'非取引の最大',sorted([(round(abs(v(d)),3),str(d)) for d in DX.index if d>dt.date(2025,1,3) and d not in Q],reverse=True)[:4])
q=cser('NASDAQ100','America/New_York',16); q=q[[x.date() not in set(USH) or x.date()==dt.date(2025,1,9) for x in q.index]]; q.index=[x.date() for x in q.index]; h=q[q.index<dt.date(2025,10,13)].iloc[-22:]; print({str(k)[5:]:round(x) for k,x in h.items()}); print(len(q))
h=q[q.index<dt.date(2026,7,17)].iloc[-20:]; print({str(k)[5:]:round(x) for k,x in h.items()})
