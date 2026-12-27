"""Auto propulsion trend lines for the review page (CHART_READING 7-6..7-14): per TF (H4, D1), in that TF's auto Dow direction, the
lower (upper) convex hull of the lows (highs) from the trend's origin; the line is its newest section whose two vertices are
confirmed swing points at least GAP apart. A line ends when a newer section replaces it, when the Dow trend flips, GRACE after a
whole candle body closes beyond it (then no new line until the trend makes a new extreme), or when price is FAR ATR away.
Rows: [from, to, ta, pa, tb, pb, side, broken_at or 0] in JST minutes (page time)."""
import sys,json,numpy as np,pandas as pd
EXT,RALLY,ONLY,OUT=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3].split(','),sys.argv[4]
TOLW=float(sys.argv[5]) if len(sys.argv)>5 else -1   # 12/25 user: when a new point forms, draw from the oldest point the line can keep; the points between may poke out by wick up to TOLW x ATR, never by body
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def fr(rule):
    d=m.resample(rule).agg(agg).dropna().copy(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); d=d.reset_index(drop=True)
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); d['atr']=tr.ewm(alpha=1/14).mean().values; return d
P={'M15':dict(rule='15min',bar=15,N=8,K=3,gap=180,look=2*1440,grace=180,far=8),
   'H1':dict(rule='1h',bar=60,N=6,K=3,gap=720,look=5*1440,grace=720,far=8),
   'H4':dict(rule='4h',bar=240,N=6,K=3,gap=2*1440,look=20*1440,grace=2*1440,far=8),
   'D1':dict(rule='1D',bar=1440,N=3,K=2,gap=8*1440,look=120*1440,grace=7*1440,far=8)}
out={}
for tf,p in P.items():
    if tf not in ONLY: continue
    X=fr(p['rule']); J=X.J.values; o,h,l,c,A=(X[k].values for k in 'o h l c atr'.split())
    st=json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['st']; ST=np.array([r[0] for r in st]); TR=np.array([r[1] for r in st])
    rows=[]; cur=None; blocked=None; prev_s=0; HS=dict(tc=None,org=None,H=[],last=-1)
    def close(t):
        global cur
        if cur: cur[1]=int(t); rows.append(cur); cur=None
    for j in range(50,len(X)):
        now=J[j]+p['bar']                                      # bar j has closed
        k=np.searchsorted(ST,now,'right')-1
        if k<0: continue
        s=int(TR[k])
        if s!=prev_s: close(now); blocked=None; prev_s=s
        k0=k
        while k0>0 and TR[k0-1]==s: k0-=1
        tc=ST[k0]
        if cur:                                                 # state of the line on show
            ia,ib=np.searchsorted(J,cur[2]),np.searchsorted(J,cur[4])     # 12/24: linear in bars, as the chart and MT5 draw it (weekends do not count)
            v=cur[3]+(cur[5]-cur[3])*(j-ia)/max(1,ib-ia)
            if not cur[7] and ((max(o[j],c[j])<v) if s>0 else (min(o[j],c[j])>v)):
                cur[7]=int(now); ext=(h if s>0 else -l)[np.searchsorted(J,cur[2]):j+1].max(); blocked=ext
            if cur[7] and now-cur[7]>=p['grace']: close(now); continue
            if s*(c[j]-v)>p['far']*A[j]: close(now); continue
        if blocked is not None:
            if (h[j] if s>0 else -l[j])>blocked: blocked=None
            else: continue
        if cur and cur[7]: continue
        i0=np.searchsorted(J,tc-p['look']); i1=j-p['N']
        if i1-i0<5: continue
        y=(l if s>0 else -h)                                      # work as if rising (support under lows)
        if HS['tc']!=(tc,s):                                      # new trend: rebuild the hull from its origin
            org=i0+int(np.argmin(y[i0:i1+1])); HS.update(tc=(tc,s),org=org,H=[],last=org-1)
        if y[i1]<y[HS['org']]: HS.update(org=i1,H=[],last=i1-1)   # a new extreme: the hull starts again there
        H=HS['H']
        for i in range(HS['last']+1,i1+1):
            while len(H)>=2:
                a,b=H[-2],H[-1]
                if (J[b]-J[a])*(y[i]-y[a])-(y[b]-y[a])*(J[i]-J[a])<=0: H.pop()
                else: break
            H.append(i)
        HS['last']=i1; org=HS['org']
        H=[i for i in H[-12:] if y[i]<=y[max(org,i-p['K']):i+p['K']+1].min()]          # vertices must be swing lows
        seg=None
        for a,b in zip(H[-2::-1],H[:0:-1]):
            hy=(h if s>0 else -l)
            nh=hy[b+1:j+1].max(initial=-1e9)
            if J[b]-J[a]>=p['gap'] and y[b]>y[a] and nh>hy[a:b+1].max()+EXT*A[j] and nh-y[b]>=RALLY*A[j]: seg=(a,b); break   # point 2 confirmed: a clear new extreme and a real rally
        if not seg: continue
        a,b=seg
        if TOLW>=0:                                               # widen: earliest hull vertex a2 whose line a2-b only wick-pokes
            hy=(h if s>0 else -l); yb=(np.minimum(o,c) if s>0 else -np.maximum(o,c))
            for a2 in HS['H']:
                if a2>=a or y[a2]>=y[b] or J[b]-J[a2]>p['look']: continue
                idx=np.arange(a2,b+1); v=y[a2]+(y[b]-y[a2])*(idx-a2)/(b-a2)
                if (v-y[idx]).max()<=TOLW*A[j] and (yb[idx]>=v-0.02*A[j]).all(): a=a2; break
        ta,tb=int(J[a]),int(J[b]); pa,pb=float(l[a] if s>0 else h[a]),float(l[b] if s>0 else h[b])
        if cur and cur[2]==ta and cur[4]==tb: continue
        close(now); cur=[int(now),0,ta,round(pa,5),tb,round(pb,5),s,0]
    close(J[-1]+p['bar'])
    out[tf]=rows; print(tf,len(rows),'本',f"平均の表示 {np.mean([r[1]-r[0] for r in rows])/1440:.1f} 日",f"割れで終わり {sum(1 for r in rows if r[7])}")
json.dump(out,open(OUT,'w'),separators=(',',':'))
