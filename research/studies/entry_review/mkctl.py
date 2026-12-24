"""Auto correction trend lines for the review page replay (12/24 user), every timeframe. In that TF's auto Dow trend (up), after the latest
highest high E (within LOOK), the correction TL is the last section of the upper hull through E and the lower highs made after it (confirmed
Dow pivots). It is replaced when a new lower high changes the hull, ends when the trend flips or a new high is made beyond E, and when a
whole candle body closes beyond it it is drawn dashed for GRACE, then removed. Down trend: the same with lows.
Rows: [from, to, ta, pa, tb, pb, side(trend), broken_at or 0] in JST minutes."""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
P={'M15':('15min',15,2*1440,180),'H1':('1h',60,5*1440,720),'H4':('4h',240,20*1440,2*1440),'D1':('1D',1440,120*1440,7*1440)}
out={}
for tf,(rule,bar,look,grace) in P.items():
    X=m.resample(rule).agg(agg).dropna()
    if tf=='D1': X=X[X.index.dayofweek<5]
    J=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); o,h,l,c=(X[k].values for k in 'ohlc')
    D=json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')); PV=sorted(D['piv'],key=lambda r:r[4]); ST=D['st']
    STK=np.array([r[0] for r in ST]); TR=np.array([r[1] for r in ST])
    piv={}; pi=0; rows=[]; cur=None; key=None; dirty=True; prev=None
    def close(t):
        global cur
        if cur: cur[1]=int(t); rows.append(cur); cur=None
    for j in range(len(J)):
        now=int(J[j])+bar
        while pi<len(PV) and PV[pi][4]<=now: piv[PV[pi][0]]=PV[pi]; pi+=1; dirty=True
        k=np.searchsorted(STK,now,'right')-1
        if k<0: continue
        s=int(TR[k]); k0=k
        while k0>0 and TR[k0-1]==s: k0-=1
        tc=int(STK[k0])
        if (s,tc)!=prev: close(now); prev=(s,tc); dirty=True
        if cur:
            ia,ib=np.searchsorted(J,cur[2]),np.searchsorted(J,cur[4])     # linear in bars, as the chart and MT5 draw it
            ln=cur[3]+(cur[5]-cur[3])*(j-ia)/max(1,ib-ia)
            if not cur[7] and s*(min(o[j],c[j]) if s>0 else max(o[j],c[j]))>s*ln: cur[7]=now
            if cur[7] and now-cur[7]>=grace: close(now); key=('done',key); continue
            if s*((h if s>0 else l)[j]-cur[3 if cur[2]==key[2] else 3])>0 and s*((h if s>0 else l)[j])>s*key[1]: close(now); key=None
        if not dirty: continue
        dirty=False
        Q=sorted([r for r in piv.values() if r[1]==s and r[2]>=max(tc-look,now-look)],key=lambda r:r[2])
        if not Q: continue
        e=max(range(len(Q)),key=lambda q:s*Q[q][3]); A=Q[e:]
        if len(A)<2: continue
        H=[]
        for r in A:                                  # upper hull (lower hull for a down trend, by sign)
            while len(H)>=2:
                a,b=H[-2],H[-1]
                if (b[2]-a[2])*(s*-r[3]+s*a[3])-(s*-b[3]+s*a[3])*(r[2]-a[2])<=0: H.pop()
                else: break
            H.append(r)
        a,b=H[-2],H[-1]
        if s*(b[3]-a[3])>=0: continue
        nk=(a[2],Q[e][3],b[2])
        if cur and (cur[2],cur[4])==(a[2],b[2]): continue
        if cur and cur[7]: continue                  # a broken line stays dashed until its grace ends
        if key and key[0]=='done' and key[1] and key[1][2]==b[2]: continue
        close(now); cur=[now,0,int(a[2]),round(float(a[3]),5),int(b[2]),round(float(b[3]),5),s,0]; key=(a[2],Q[e][3],b[2])
    close(int(J[-1])+bar); out[tf]=rows
    print(tf,len(rows),'本',f"平均の表示 {np.mean([r[1]-r[0] for r in rows])/1440:.1f} 日",f"割れ {sum(1 for r in rows if r[7])}",flush=True)
json.dump(out,open(f'{SP}/review/data/ctl_EURUSD.json','w'),separators=(',',':'))
