"""12/25: score a line set against your 16 redraw judgments (2 rounds of 8). A shown line counts as 'still there' if a line of the set from
the same 1st point runs within 0.3 ATR of it over its span (+10 bars). Good ones should still be there; bad ones should be gone;
round-1 #7 should be redrawn through 04-30 11:00. argv: prefix (reads <prefix>_ptl.json / _ctl.json)"""
import json,datetime,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'; sys.path.insert(0,SP); from rvlib import server_to_jst_min
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); FR={}
for tf,rule in (('H1','1h'),('H4','4h')):
    Y=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna(); J=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index)))
    pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values; FR[tf]=(J,A)
C1=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/check/check_20261225_redraw8.json'))['look']
C2=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/check/check_20261225_redraw8_v2.json'))['look']
D={nm:json.load(open(f'{sys.argv[1]}_{nm}.json')) for nm in ('ptl','ctl')}
def near(q,tf):
    J,A=FR[tf]; g=lambda t:J.searchsorted(t,'right')-1; a,mm=g(q['ta']),g(q['tb']); idx=np.arange(a,mm+11)
    v=lambda r:r[3]+(r[5]-r[3])*(idx-g(r[2]))/max(1,g(r[4])-g(r[2]))
    vq=q['pa']+(q['pb']-q['pa'])*(idx-a)/max(1,mm-a); best=None
    for nm in D:
        for r in D[nm][tf]:
            if abs(r[2]-q['ta'])<=60 and (r[5]-r[3])*(q['pb']-q['pa'])>0:
                d=np.max(np.abs(v(r)-vq)/A[idx]); best=(d,r) if best is None or d<best[0] else best
    return best
ok=0
for name,g,x in [('1-'+str(i),'良' if i!=7 else '直す',x) for i,x in enumerate(C1,1)]+[('2-'+str(i),'良' if i in (1,6) else '悪',x) for i,x in enumerate(C2,1)]:
    q=x['ln']; tf=q['tf']; b=near(q,tf); d=b[0] if b else 9
    if g=='直す':
        pts=[f(r[4]) for nm in D for r in D[nm][tf] if abs(r[2]-q['ta'])<=60]; res='OK' if '04-30 11:00' in pts else '×'
    else: res='OK' if (g=='良')==(d<=0.3) else '×'
    ok+=res=='OK'; print(name,g,tf,f(q['ta']),'→',f(q['tb']),'一番近い線',f(b[1][4]) if b else '-','差',round(d,2),'ATR',res)
print('あなたの判断と合う',ok,'/16')
