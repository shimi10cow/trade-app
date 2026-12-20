import pandas as pd, numpy as np
X=pd.read_pickle('dv2_trades.pkl')
def st(Z): return pd.Series({'n':len(Z),'差10':Z.差10.mean(),'先2':Z.先2ATR.mean(),'伸10中':Z.mfe10.median()})
print('all', X.groupby('half').apply(st).round(2).to_string())
for col in ('wave','late_ng','pTL','d1','w1','over','range','gate','line2','why','trig'):
    print('\n==',col); print(X.groupby([col,'half']).apply(st).unstack('half').round(2).to_string())
