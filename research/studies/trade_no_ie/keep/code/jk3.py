import jk; from jk import *
rng=np.random.default_rng(3); 
def one(seed):
    r=np.random.default_rng(seed); tf=[x for x in C if x.weekday() in(3,4)]; mt=[x for x in C if x.weekday()<4]
    jk.TT={'O':(set(r.choice(tf,9,replace=False)),set(tf),None,0),'K1':(set(r.choice(mt,26,replace=False)),set(mt),'JPY',1)}
    jk.YB={t:(np.array([c in a for c in C]),np.array([c in b for c in C])) for t,(a,b,_,_) in jk.TT.items()}
    q=jk.job('NY16'); return float(q['O'][0][0]),float(q['K1'][0][0])
if __name__=='__main__':
    with Pool(3) as P: print('でたらめな日付での最高F1 (O, K1)',P.map(one,range(9)))
