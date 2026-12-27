import io,contextlib,sys,datetime as dt
with contextlib.redirect_stdout(io.StringIO()):
    from cl import *; import jk2; from rest import sig,SG
    from trig import USH
D=lambda s:dt.date(2000+int(s[:2]),int(s[3:5]),int(s[6:]))
q=cser('NASDAQ100','America/New_York',16); q=q[[x.date() not in set(USH) or x.date()==dt.date(2025,1,9) for x in q.index]]; q.index=[x.date() for x in q.index]
sK=sig('NY16',SG['EUR'],3,60,1); f=lambda v,d:round(float(v[d]),2) if d in v else None
DX=pd.read_pickle('w25/dx.pkl')['NASDAQ100'].c; z=DX.pct_change(); z=z/z.rolling(60).std().shift(1)
for n,ds in dict(F=['25-10-13','26-07-17'],N=['26-06-08','26-12-11','26-02-06','25-04-22'],J=['25-01-10','26-12-15','25-07-03','26-02-27','26-03-16','26-03-23','26-11-23','25-10-30','26-01-16','25-04-01','26-03-02'],K1=['25-03-11','26-12-15'],K2=['26-12-16','26-03-25'],G5=['26-12-18','25-04-09','26-04-27','26-10-19']).items():
    o=[]
    for s in ds:
        d=D(s); h=q[q.index<d]
        try: v=round((h.iloc[-1]/h.iloc[-21:-1].min()-1)*100,2) if n=='F' else round((h.iloc[-1]/h.iloc[-6]-1)*100,2) if n=='N' else f(jk2.vJ,d) if n=='J' else f(jk2.vK,d) if n=='K1' else f(sK,d) if n=='K2' else round(z[z.index<d].iloc[-1],2)
        except Exception as e: v='なし'
        o.append(f'{s}:{v}')
    print(n,o)
