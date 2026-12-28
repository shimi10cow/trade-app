# 12/28 (user: 「全部（の水平線に）期間を設けましょう」「出入口から、（ブレイクからの日数の）グループを出してみて」):
#  for every entry of the standard (results/wide_std) and each horizontal ground it used, days from the line's event to the touch:
#   出入口: the H4 turn into the entry direction / 前の高値・砦: the first H4 close beyond the newest broken H4 high (as hz2.hz_new)
#   2回止まった: the second of the two H4 lows (highs) within 0.3 ATR4 nearest the touch (as cand_v7.twice, TWICE=4 window not re-checked)
#  ダブルボトムのネック is already cut at 10 days (DBDAYS). → results/hz_age_wide_std.md
import json, sys, numpy as np, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0, SP)
from rvlib import server_to_jst_min
ER='/home/user/trade-app/research/studies/entry_review'
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def bars(rule,mins):
    X=m.resample(rule).agg(agg).dropna(); J=server_to_jst_min(pd.DatetimeIndex(X.index))+mins
    tr=np.maximum(X.h-X.l,np.maximum(abs(X.h-X.c.shift()),abs(X.l-X.c.shift()))); return np.asarray(J),X.h.values,X.l.values,X.c.values,tr.rolling(14).mean().values
HJ,Hh,Hl,Hc,A4=bars('4h',240); MJ,Mh,Ml,Mc,_=bars('15min',15)
D=json.load(open(f'{SP}/review/data/dow_EURUSD_H4.json')); P4=D['piv']; PK=np.array([r[4] for r in P4]); S4=D['st']; T4=np.array([r[0] for r in S4])
yr=lambda t: pd.Timestamp(int(t)*60,unit='s').year
def door_t(v,t):
    k=T4.searchsorted(t,'right')-1
    if k<1 or S4[k][1]!=v: return None
    while k>0 and S4[k-1][1]==v: k-=1
    return S4[k][0]
def ph_t(v,t):
    j=HJ.searchsorted(t,'right')-1
    for r in [r for r in P4[:PK.searchsorted(t,'right')] if r[1]==v and r[2]>=t-120*1440][::-1]:
        k0=HJ.searchsorted(r[2],'right'); br=[k for k in range(k0,j+1) if v*(Hc[k]-r[3])>0]
        if br: return int(HJ[br[0]])
    return None
def tw_t(v,t,x):
    j=HJ.searchsorted(t,'right')-1; a=A4[j]; L=[r for r in P4[:PK.searchsorted(t,'right')] if r[1]==-v and r[2]>=t-120*1440]; best=None
    for i in range(len(L)):
        for k in range(i+1,len(L)):
            if abs(L[i][3]-L[k][3])<=0.3*a:
                p=(L[i][3]+L[k][3])/2
                if abs(x-p)<=0.3*a and (best is None or abs(x-p)<best[0]): best=(abs(x-p),L[k][2])
    return best[1] if best else None
W=json.load(open(f'{ER}/results/wide_std/wide.json')); rows={'出入口':[],'前の高値':[],'砦':[],'2回止まった':[]}
for e in W:
    v,t=e['v'],e['t0']; i=MJ.searchsorted(t,'right')-1; x=float((Ml if v>0 else Mh)[i-3:i+1].min() if v>0 else (Mh)[i-3:i+1].max())
    for g,f in (('出入口',lambda: door_t(v,t)),('前の高値',lambda: ph_t(v,t)),('砦',lambda: ph_t(v,t)),('2回止まった',lambda: tw_t(v,t,x))):
        if g in e['kinds']:
            ev=f()
            if ev is not None: rows[g].append(dict(d=(t-ev)/1440,mfe=e['mfe'],te=e['te']))
r=lambda a: f"{round(100*sum(x['mfe']>=2 for x in a)/len(a))}%（{len(a)}）" if a else '-'
B=[(0,1),(1,2),(2,3),(3,5),(5,7),(7,10),(10,15),(15,20),(20,30),(30,999)]
out=[f'# 水平線のきっかけから触れるまでの日数（基準 {len(W)} 件、取ってある年を除く）','',
     'きっかけ：出入口＝4H の転換、前の高値・砦＝高値を 4H の終値で抜けた時、2回止まった＝2 回目の安値（売りは高値）。2R（件数）、偶／奇＝偶数年／奇数年。1 つの入りに根拠が 2 つあれば両方に数える。','']
for g,a in rows.items():
    out+=[f'## {g}（日数が分かった入り {len(a)} 件）','','| 日数 | 2R（件数） | 偶数年 | 奇数年 | ここまでの累計 |','|---|---|---|---|---|']
    for lo,hi in B:
        s=[x for x in a if lo<=x['d']<hi]; c=[x for x in a if x['d']<hi]
        if s: out.append(f"| {lo}〜{hi if hi<999 else ''} 日 | {r(s)} | {r([x for x in s if yr(x['te'])%2==0])} | {r([x for x in s if yr(x['te'])%2])} | {r(c)} |")
    out.append('')
open(f'{ER}/results/hz_age_wide_std.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
