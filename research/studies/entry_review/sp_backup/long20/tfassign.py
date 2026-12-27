"""12/24 user: a line belongs to the highest timeframe whose Dow recognises both of its points (a pivot of that TF, same price, its bar
covering the point, known by the time the line is shown). Lines whose points only a lower TF sees move down; lines no TF's Dow sees are
dropped. Same line in two TFs: kept once.
12/24 (2): a TF also needs its two points far enough apart in that TF (GAP, as mkptl2: M15 3h, H1 12h, H4 2d, D1 8d), else the next TF down;
a line flatter than FLAT x ATR per 10 bars of its TF is dropped (the user draws those as horizontal lines). argv: in.json out.json [FLAT=0.3]"""
import numpy as np,pandas as pd
sys_path=__import__('sys').path; sys_path.insert(0,'/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad')
from rvlib import server_to_jst_min
import sys,json,collections
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
B={'D1':1440,'H4':240,'H1':60,'M15':15}; ORD=['D1','H4','H1','M15']
GAP={'M15':180,'H1':720,'H4':2*1440,'D1':8*1440}
MAXSPAN={'M15':2*1440,'H1':7*1440,'H4':40*1440}   # 12/24 (3) user: a wide line is drawn on the next TF up
FLAT=float(sys.argv[3]) if len(sys.argv)>3 else 0.3
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); BJ={}; BA={}
for tf,rule in (('M15','15min'),('H1','1h'),('H4','4h'),('D1','1D')):
    X=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': X=X[X.index.dayofweek<5]
    BJ[tf]=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); pc=X.c.shift()
    BA[tf]=pd.concat([X.h-X.l,(X.h-pc).abs(),(X.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
PV={}
for tf in ORD:
    d=collections.defaultdict(list)
    for r in json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv']: d[round(r[3],5)].append((r[2],r[4],r[1]))
    PV[tf]=d
def find(tf,t,p,bx,known,kind):
    for a,k,kd in PV[tf].get(round(p,5),()):
        if kd==kind and k<=known and a<t+bx and t<a+B[tf]: return a
    return None
D=json.load(open(sys.argv[1])); out={tf:[] for tf in ORD}; seen=collections.defaultdict(list); st=collections.Counter()
for tf0 in ORD:
    for r in D.get(tf0,[]):
        kind=-1 if (r[6]>0)==(r[3]<r[5] or True) else 1
        # point kind: a rising support (or the lows of a down-trend correction line) joins lows; otherwise highs
        kind=-1 if r[3]<r[5] else 1
        lv=None
        for tf in ORD:
            a=find(tf,r[2],r[3],B[tf0],r[0],kind); b=find(tf,r[4],r[5],B[tf0],r[0],kind) if a is not None else None
            if a is not None and b is not None and b-a>=GAP[tf]: lv=(tf,a,b); break
        if not lv: st[(tf0,'消す')]+=1; continue
        tf,a,b=lv
        while tf in MAXSPAN and b-a>MAXSPAN[tf]: tf=ORD[ORD.index(tf)-1]; st[(tf0,'広いので上へ')]+=1
        ia,ib=BJ[tf].searchsorted(a),BJ[tf].searchsorted(b)
        if abs(r[5]-r[3])/max(1,ib-ia)/BA[tf][ia]*10<FLAT: st[(tf0,'水平すぎ')]+=1; continue
        key=(tf,r[3],r[5])
        if any(r[0]<t and f<r[1] for f,t in seen[key]): st[(tf0,'重複')]+=1; continue
        seen[key].append((r[0],r[1])); st[(tf0,'→'+tf)]+=1
        out[tf].append([r[0],r[1],int(a),r[3],int(b),r[5],r[6],r[7]])
for tf in ORD: out[tf].sort()
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
for tf0 in ORD: print(tf0,{k[1]:v for k,v in st.items() if k[0]==tf0})
