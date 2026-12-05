import pandas as pd, numpy as np, glob
A = pd.concat([pd.read_pickle(f) for f in glob.glob('p_*.pkl')], ignore_index=True)
A['half'] = np.where(A.t < '2024-04-20', 1, 2)
FX = A[~A.sym.isin(['EURUSD', 'USDJPY'])].copy()
FX['score'] = FX.h4maj + FX.h1maj + FX.d75slope + FX.d2075
def st(d):
    if not len(d): return '-'
    k = max(1, int(len(d) * .05)); trim = d.R.sort_values().iloc[:-k].mean()
    return f'{len(d)}回 {d.R.mean():+.2f} 前{d[d.half==1].R.sum():+.0f}/後{d[d.half==2].R.sum():+.0f} 削{trim:+.2f} 勝{(d.R>0.2).mean():.0%}'
print('向きの一致数（H4ダウ・H1ダウ・日足75上向き・日足20>75）')
for s in range(5): print(s, st(FX[FX.score == s]))
print('一致4つ', st(FX[FX.score == 4]))
print('日足75上向き & H4傾き>=.35', st(FX[(FX.d75slope==1)&(FX.sl4>=.35)]))
print('日足75上向き & H4傾き<.35', st(FX[(FX.d75slope==1)&(FX.sl4<.35)]))
print('\n日足75上向き、通貨別')
for s, d in FX[FX.d75slope == 1].groupby('sym'): print(s, st(d))
print('\n年別（日足75上向き、9通貨）'); print(FX[FX.d75slope==1].groupby(FX.t.dt.year).R.agg(['count','sum']).round(1).T)
