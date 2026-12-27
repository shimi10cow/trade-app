import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def fr(rule):
    d=m.resample(rule).agg(agg).dropna(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); return d.reset_index(drop=True)
F={'M15':m.reset_index(drop=True).assign(J=server_to_jst_min(pd.DatetimeIndex(m.index))),'H1':fr('1h'),'H4':fr('4h')}
d1=m.resample('1D').agg(agg).dropna(); d1=d1[d1.index.dayofweek<5]; d1['J']=server_to_jst_min(pd.DatetimeIndex(d1.index)); F['D1']=d1.reset_index(drop=True)
def atr(d,n=14):
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); return tr.ewm(alpha=1/n).mean()
for k in F: F[k]['atr']=atr(F[k]); F[k]['ma20']=F[k].c.rolling(20).mean(); F[k]['ma75']=F[k].c.rolling(75).mean()
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')) for tf in ['D1','H4','H1','M15']}
def dow(tf,t):
    st=[r for r in DW[tf]['st'] if r[0]<=t]; return ('上' if st[-1][1]>0 else '下') if st else '-'
objs=json.load(open(sys.argv[1]))['objs']; f=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
for o in objs:
    if o['type'] not in('pb','ps'): continue
    sd=1 if o['type']=='pb' else -1; t=o['t1']; P=o['p1']; H4=F['H4']; M=F['M15']
    i4=H4.J.searchsorted(t,'right')-1; A=H4.atr[i4-1]
    j=M.J.searchsorted(t)   # first M15 bar of the marked bar
    fut=M.iloc[j:]; 
    def ex(days):
        w=fut[fut.J<t+days*1440]; return ((w.h.max()-P)/A,(P-w.l.min())/A) if sd>0 else ((P-w.l.min())/A,(w.h.max()-P)/A)
    # how close to the real low: lowest low within +-24h vs P
    w=M[(M.J>=t-1440)&(M.J<t+1440)]; best=w.l.min() if sd>0 else w.h.max()
    h1=F['H1']; i1=h1.J.searchsorted(t,'right')-1; c=h1.c[i1-1]
    prev=h1.iloc[max(0,i1-24):i1]; drop=(prev.h.max()-P)/A if sd>0 else (P-prev.l.min())/A
    ctx=dict(D1=dow('D1',t),H4=dow('H4',t),H1=dow('H1',t),M15=dow('M15',t))
    ma=f"H4:{'上' if H4.c[i4-1]>H4.ma20[i4-1] else '下'}20/{'上' if H4.c[i4-1]>H4.ma75[i4-1] else '下'}75 H1:{'上' if c>h1.ma20[i1-1] else '下'}20/{'上' if c>h1.ma75[i1-1] else '下'}75"
    lines=[x for x in objs if x['type'] in('t','b','h') and x.get('rt') is not None and x['rt']<=t]
    print(f"{'▲' if sd>0 else '▼'} {f(t)} ({o.get('tf')}) 置いた時点{f(o['rt'])} | 本当の安値との差 {(P-best)/A*sd:+.2f}ATR | 前24hの下げ {drop:.1f}ATR | ダウ {ctx} | {ma} | 1日 伸び{ex(1)[0]:.1f}/逆{ex(1)[1]:.1f} 3日 {ex(3)[0]:.1f}/{ex(3)[1]:.1f} 5日 {ex(5)[0]:.1f}/{ex(5)[1]:.1f} | 入る前に引いてあった線 {len(lines)}")
print()
h1=F['H1']
for o in objs:
    if o['type']!='pb': continue
    t=o['t1']; i=h1.J.searchsorted(t); w=h1.iloc[i-3:i+4]; A=F['H4'].atr[F['H4'].J.searchsorted(t,'right')-2]
    k=w.l.idxmin(); print(f(t), f"P={o['p1']:.5f} 当該H1 L={h1.l[i]:.5f} H={h1.h[i]:.5f} | ±3本の最安 {w.l.min():.5f} @{f(h1.J[k])} 差{(o['p1']-w.l.min())/A:+.2f}ATR | 後の最安(5日) {(o['p1']-h1[(h1.J>=t)&(h1.J<t+7200)].l.min())/A:+.2f}ATR")
print()
def flip(tf,t):
    st=[r for r in DW[tf]['st'] if r[0]<=t+60]; cur=st[-1][1]; k=len(st)-1
    while k>0 and st[k-1][1]==cur: k-=1
    return ('上' if cur>0 else '下')+f"に{(t+60-st[k][0])/60:.0f}h前"
for o in objs:
    if o['type']!='pb': continue
    t=o['t1']; print(f(t),'M15ダウ',flip('M15',t),'| H1ダウ',flip('H1',t))
