import pandas as pd,numpy as np
R=pd.read_pickle('w25/ratio.pkl'); R['unit']=np.where(R.p.str.endswith('JPY'),1000,np.where(R.p=='NASDAQ100',R.uj,R.conv*10)); R['act']=R.pl/R.lot/R.unit
R['e']=R.lot*0+.005/R.lot  # lot rounding share
def rob(g):
    # act = k*mv - c, robust IRLS
    X=np.c_[g.mv,-np.ones(len(g))]; w=np.ones(len(g)); y=g.act.values
    for _ in range(40):
        W=X*w[:,None]; b=np.linalg.lstsq(W,y*w,rcond=None)[0]; r=np.abs(y-X@b); w=1/np.sqrt(np.maximum(r,.4))
    return round(b[0],3),round(b[1],2),len(g)
for p,g in R.groupby('p'):
    if p=='NASDAQ100': continue
    print(p,{q:rob(h) for q,h in g.groupby('Q') if len(h)>=5}) ; print('   市場USDJPY',{q:round(h.uj.mean(),1) for q,h in g.groupby('Q')})
print('ロジック別'); 
for n,g in R[R.p!='NASDAQ100'].groupby('n'): print(n,{y:rob(h) for y,h in g.groupby([d.year for d in g.d]) if len(h)>=5})
g=R[(R.p=='EUR/JPY')].sort_values('d'); g['k']=(g.act+2.8)/g.mv; g=g[g.mv.abs()>20]; print(g[['n','d','lot','mv','act','px','uj','k']].round(3).to_string())
