import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('predall.py').read())
D_=lambda r,p,x:set(A[(A.strategy==r)&(A.pair==p)&(A.dir==x)&(A.date<=D1)].date)
def tab(n_,f,a): print(n_,f'{len(f&a)}/{len(f)} ({len(a)})','曜日',' '.join(f"{'月火水木金'[w]}{sum(d.weekday()==w for d in f&a)}/{sum(d.weekday()==w for d in f)}({sum(d.weekday()==w for d in a)})" for w in range(5)),'年',[(k,sum(d.year==k for d in f&a),sum(d.year==k for d in f)) for k in(2025,2026)])
hb,hs=D_('H','NASDAQ100','buy'),D_('H','NASDAQ100','sell')
for pc in(1.5,1.9,2.0):
    for at_ in(.95,1.0,1.05):
        fb={d for d in days if na.get(d,0)<=-pc and nA.get(d,0)<=-at_}; tab(f'H買 {pc}% {at_}ATR',fb,hb)
for pc in(1.5,1.9,2.0,2.1):
    for at_ in(0,.7,.9,1.0): tab(f'H売 {pc}% {at_}ATR',{d for d in days if na.get(d,0)>=pc and nA.get(d,0)>=at_},hs)
print('H buy actual', [(S_(d),round(na[d],2),round(nA[d],2)) for d in sorted(hb) if not(na[d]<=-2 and nA[d]<=-1)]); print('H sell actual',[(S_(d),round(na[d],2),round(nA[d],2)) for d in sorted(hs)])
gb_,gs=D_('G5','USD/JPY','buy'),D_('G5','USD/JPY','sell')
for at_ in(.85,.9,1.0):
    tab(f'G5買 {at_}',{d for d in days if nA.get(d,0)<=-at_ and d not in aft},gb_); tab(f'G5売 {at_}',{d for d in days if nA.get(d,0)>=at_ and d not in JPH|USH|lastFri},gs)
for r,p,x in(('F','AUD/USD','sell'),('J','GBP/USD','sell'),('K1','EUR/JPY','buy'),('K2','EUR/JPY','sell'),('N','AUD/USD','sell'),('L','GBP/JPY','buy')): tab(r,{d for d,q,sd,k in O if (k,q,sd)==(r,p,x)},D_(r,p,x))
