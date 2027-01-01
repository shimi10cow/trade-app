# 1/1 (あなた「水平線からどれだけ抜けたか、かつ、越える前にどれだけ上がってきたか（エネルギーを使いすぎていないか）。一気に上がってギリ越えは調整を食らいやすい」): count only
import json, sys, numpy as np, pandas as pd
SPD='/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0,SPD); from rvlib import server_to_jst_min
S=sys.argv[1]; W=sys.argv[2]
m=pd.read_pickle(f'{SPD}/{S}_long_server.pkl')
H=m.resample('240min').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
T=np.asarray(server_to_jst_min(pd.DatetimeIndex(H.index))); h,l,c=H.h.values,H.l.values,H.c.values
tr=np.maximum(h-l,np.maximum(abs(h-np.r_[c[0],c[:-1]]),abs(l-np.r_[c[0],c[:-1]]))); A=pd.Series(tr).rolling(14,min_periods=1).mean().values
E=json.load(open(f'results/{W}/wide.json')); R=[]
for e in E:
    ks=e['hk'].split('・'); k=[x for x in ks if x in ('前の高値','出入口')]
    if len(ks)!=1 or not k: continue
    v=e['v']; lv=e['lv']; j0=T.searchsorted(e['t0'],'right')-1; y=h if v>0 else l
    cand=[i for i in range(j0-1,max(0,j0-600),-1) if abs(y[i]-lv)<=1e-7+1e-9*abs(lv)]
    if not cand: continue
    i0=cand[0]; br=[i for i in range(i0+1,j0+1) if v*(c[i]-lv)>0]
    if not br: continue
    ib=br[0]; a=A[ib]; z=(l if v>0 else -h)[i0:ib+1]; il=i0+int(np.argmin(z*(1 if v>0 else 1)))   # the low (buy) between the high and the break = where the run-up started
    lo=(l if v>0 else h)[il]
    R.append(dict(k=k[0],bx=v*(c[ib]-lv)/a,up=v*(c[ib]-lo)/a,nb=ib-il,ok2=e.get('mfe',0)>=2,te=e['te'],v=v))
print(S,W,len(R),'件、2R 全体',f"{100*np.mean([r['ok2'] for r in R]):.0f}%")
def tab(X,key,bins,lab):
    print(f'\n{lab}\n| 幅 | 件数 | 2R 届く |\n|---|---|---|')
    for a,b in bins:
        Y=[r for r in X if a<=r[key]<b]
        if Y: print(f'| {a}〜{b} | {len(Y)} | {100*np.mean([r["ok2"] for r in Y]):.0f}% |')
tab(R,'up',[(0,2),(2,3),(3,4),(4,6),(6,99)],'越える前の上げ幅（抜けた足の終値 − その前の一番安い安値、ATR4）')
tab(R,'nb',[(0,3),(3,6),(6,12),(12,999)],'その安値から抜けるまでの H4 の本数')
print('\n越え幅 × 上げ幅（2R 届く・件数）\n| | 上げ 3 ATR4 未満 | 上げ 3〜5 | 上げ 5 以上 |\n|---|---|---|---|')
for a,b,nm in ((0,0.3,'ギリ越え 0.3 未満'),(0.3,0.6,'0.3〜0.6'),(0.6,99,'0.6 以上')):
    row=[]
    for u0,u1 in ((0,3),(3,5),(5,99)):
        Y=[r for r in R if a<=r['bx']<b and u0<=r['up']<u1]; row.append(f"{100*np.mean([r['ok2'] for r in Y]):.0f}%（{len(Y)}）" if Y else '-')
    print(f'| {nm} | '+' | '.join(row)+' |')
