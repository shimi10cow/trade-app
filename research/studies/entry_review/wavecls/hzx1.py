# 1/1 (あなた「4 時間の水平線で、ある程度ブレイクして戻ってきてから、のある程度はどれだけか」「前の高値をどこまで見るか」): count only, existing 20-year entries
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
    v=e['v']; lv=e['lv']; j0=T.searchsorted(e['t0'],'right')-1
    y=h if v>0 else l   # buy: a broken high (the level is a high)
    # the bar that made the level: latest H4 bar before the touch whose high (buy) is at the level
    cand=[i for i in range(j0-1,max(0,j0-600),-1) if abs(y[i]-lv)<=1e-9*max(1,abs(lv))+1e-7]
    if not cand: continue
    i0=cand[0]; br=[i for i in range(i0+1,j0+1) if v*(c[i]-lv)>0]
    if not br: continue
    ib=br[0]; a=A[ib]
    ex=max(v*((h if v>0 else l)[ib:j0+1]-lv))/a        # how far it went beyond before coming back (ATR4)
    bx=v*(c[ib]-lv)/a                                  # how far the breaking close was beyond
    nb=int(sum(v*(c[ib:j0+1]-lv)>0))                  # H4 closes beyond before the touch
    R.append(dict(k=k[0],ex=ex,bx=bx,nb=nb,days=(e['t0']-T[ib])/1440,ok2=e.get('mfe',0)>=2,mfe=e.get('mfe',0),te=e['te'],v=v))
print(S,W,'入り（前の高値・出入口だけで入った）',len(R))
def tab(key,bins,lab):
    print(f'\n{lab}')
    print('| 幅 | 件数 | 2R 届く |'); print('|---|---|---|')
    for a,b in bins:
        X=[r for r in R if a<=r[key]<b]
        if X: print(f'| {a}〜{b} | {len(X)} | {100*np.mean([r["ok2"] for r in X]):.0f}% |')
tab('ex',[(0,0.5),(0.5,1),(1,1.5),(1.5,2),(2,3),(3,99)],'ブレイクの後、戻る前に線からどれだけ離れたか（ATR4）')
tab('bx',[(0,0.1),(0.1,0.3),(0.3,0.6),(0.6,1),(1,99)],'抜けた H4 の終値が線をどれだけ越えたか（ATR4）')
tab('nb',[(1,2),(2,4),(4,8),(8,16),(16,999)],'触れる前に、線の向こうで閉じた H4 の本数')
tab('days',[(0,1),(1,3),(3,5),(5,7),(7,11)],'抜けてから触れるまでの日数')
print('\n全体 2R', f"{100*np.mean([r['ok2'] for r in R]):.0f}%")
json.dump(R,open(f'{SPD}/hzx1_{S}.json','w'))
