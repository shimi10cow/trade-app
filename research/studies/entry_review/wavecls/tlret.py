# 12/27 (user: 「抜けた高値を更新した後に、すぐ戻ってくるならそのラインを使うのは嫌。時間かけて戻ってきてほしい。ルール化はまだいらんが、すぐ戻ってきた時の成績も見たい」).
# For every 推進TL touch in results/tl_family.json: on the line's own TF (page bars, to 2018 only), the first close beyond the highest high (buy) between
# the two points, and how soon the touch came after it, as a multiple of the line's span (bars). Prints 2R by bucket, even / odd years.
import json, numpy as np, pandas as pd
D=json.load(open('/tmp/claude-0/s/784052288241/scratchpad/tst/data/EURUSD.json')); s=10**D['dig']
B={}
for tf in ('H1','H4','D1'):
    e=[np.array(x) for x in D[tf]]; T=np.cumsum(e[0]); c=np.cumsum(e[1]); B[tf]=(T,(c+e[3])/s,(c+e[4])/s,c/s)
ER='/home/user/trade-app/research/studies/entry_review'
X=[x for x in json.load(open(f'{ER}/results/tl_family.json')) if x['t0']<B['H1'][0][-1]-1440]
yr=lambda t: pd.Timestamp(t*60,unit='s').year
BL={'H1':60,'H4':240,'D1':1440}
for x in X:
    T,H,L,C=B[x['tf']]; v=x['v']; ia,ib=np.searchsorted(T,x['ta']),np.searchsorted(T,x['tb'])
    hi=H[ia:ib+1].max() if v>0 else L[ia:ib+1].min()
    kt=np.searchsorted(T,x['t0']-BL[x['tf']])
    w=np.nonzero(v*(C[ib+1:kt]-hi)>0)[0]
    if not len(w): x['ret']='線の足の終値で抜けていない'; continue
    kc=ib+1+w[0]; r=(kt-kc)/max(1,ib-ia)
    x['ret']='すぐ戻った（2 点の間の 0.5 倍まで）' if r<=0.5 else '普通（0.5〜1.5 倍）' if r<=1.5 else 'ゆっくり（1.5 倍より上）'
def r2(X):
    if not X: return '0'
    E=[x for x in X if yr(x['te'])%2==0]; O=[x for x in X if yr(x['te'])%2==1]; f=lambda Y: f"{sum(x['mfe']>=2 for x in Y)/len(Y):.0%}" if Y else '-'
    return f"{len(X)} 件 2R {f(X)}（偶 {f(E)}・奇 {f(O)}）"
K=['線の足の終値で抜けていない','すぐ戻った（2 点の間の 0.5 倍まで）','普通（0.5〜1.5 倍）','ゆっくり（1.5 倍より上）']
for tf in ('D1','H4','H1'):
    print(tf); [print('  ',k,r2([x for x in X if x['tf']==tf and x['ret']==k])) for k in K]
print('全部',len(X)); [print('  ',k,r2([x for x in X if x['ret']==k])) for k in K]
