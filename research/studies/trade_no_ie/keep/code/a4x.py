import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('g5x.py').read().split("rows=[]")[0].replace("L1]","L1]"))
A['wd']=['月火水木金'[d.weekday()] for d in A.date]; print(A[A.strategy=='A4'][['date','wd','lot','r','pips','seq','時刻照合']].to_string())
print('A3',[(str(d)[2:],w) for d,w in zip(A[A.strategy=='A3'].date,A[A.strategy=='A3'].wd)])
from s1 import px
uj=DX['USD/JPY'].c
for y in(2025,2026):
    ds_=[x.date() for x in pd.bdate_range(f'{y}-12-01',f'{y}-12-31')]
    for x in ds_:
        h=uj[uj.index<x]; o=A[A.date==x]; sg=' '.join(f"{r.strategy}{'買' if r.dir=='buy' else '売'}{r.lot}" for r in o[o.pair=='USD/JPY'].itertuples())
        c=[round((h.iloc[-1]/h.iloc[-1-k]-1)*100,2) for k in(1,2,3,5,10,20)] if len(h)>20 and (x-h.index[-1]).days<5 else []
        print(x,'月火水木金'[x.weekday()],c,round(h.iloc[-1],2) if c else '','|',sg)
