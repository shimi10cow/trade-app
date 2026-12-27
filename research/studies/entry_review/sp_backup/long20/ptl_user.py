"""Which of the user's lines are propulsion lines, and what pivots / spacing / slope they use, vs the auto pivots."""
import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def atr(d,n=14):
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); return tr.ewm(alpha=1/n).mean().values
def fr(rule):
    d=(m if rule is None else m.resample(rule).agg(agg).dropna()).copy(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); d=d.reset_index(drop=True)
    d=d[(d.J>=17400000)&(d.J<=17990000)].reset_index(drop=True); d['atr']=atr(d); return d
O=json.load(open(sys.argv[1]))['objs']; f=lambda t: pd.Timestamp(t*60,unit='s').strftime('%y-%m-%d %H:%M')
F={'M15':fr(None),'H1':fr('1h'),'H4':fr('4h')}; F['D1']=None
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')) for tf in ['H4','H1','M15']}
TFM={'M15':15,'H1':60,'H4':240}
def bar(tf,t): X=F[tf]; return X.J.searchsorted(t,'right')-1
def side_of(l):
    """'lo' if the anchors sit on lows (support), 'hi' on highs"""
    tf=l.get('tf') if l.get('tf') in F and F[l.get('tf')] is not None else 'H4'; X=F[tf]; sc=0
    for t,p in ((l['t1'],l['p1']),(l['t2'],l['p2'])):
        i=bar(tf,t); sc+=(abs(p-X.l.values[i])<abs(p-X.h.values[i]))
    return 'lo' if sc==2 else 'hi' if sc==0 else 'mix'
def nearest_piv(t,p,kind):
    out=[]
    for tf in ('H4','H1','M15'):
        X=F[tf]; A=X.atr.values[bar(tf,t)]; best=None
        for r in DW[tf]['piv']:
            if r[1]!=kind or abs(r[2]-t)>3*TFM[tf]: continue
            d=abs(r[3]-p)/A
            if best is None or d<best: best=d
        out.append(f"{tf}:{'✓' if best is not None and best<=0.3 else '・'}")
    return ' '.join(out)
rows=[]
for l in sorted([l for l in O if l['type']=='t'],key=lambda l:l.get('rt',0)):
    sd=side_of(l); slope=np.sign(l['p2']-l['p1'])*(1 if l['t2']>l['t1'] else -1)
    kind='推進' if (sd=='lo' and slope>0) or (sd=='hi' and slope<0) else '調整' if (sd=='hi' and slope>0) is False and sd!='mix' else '?'
    if sd=='hi' and slope>0: kind='?(高値で上向き)'
    if sd=='lo' and slope<0: kind='?(安値で下向き)'
    A4=F['H4'].atr.values[bar('H4',max(l['t1'],l['t2']))]; days=abs(l['t2']-l['t1'])/1440
    sl=abs(l['p2']-l['p1'])/A4/max(days,1/24)
    k=-1 if sd=='lo' else 1
    print(f"{l.get('tf'):>3} 引いた{f(l['rt']) if l.get('rt') else '-':>14} {kind:6} {sd:3} 点1 {f(min(l['t1'],l['t2']))} 点2 {f(max(l['t1'],l['t2']))} 間{days:4.1f}日 傾き{sl:4.2f}ATR4/日 | 点1 {nearest_piv(min(l['t1'],l['t2']),l['p1'] if l['t1']<l['t2'] else l['p2'],k)} | 点2 {nearest_piv(max(l['t1'],l['t2']),l['p2'] if l['t1']<l['t2'] else l['p1'],k)}{' 終わり'+f(l['rend']) if l.get('rend') else ''}")
