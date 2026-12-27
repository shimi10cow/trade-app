"""current rules over the whole history for one symbol. usage: ubrun.py SYM from to outtag"""
import sys,re,time,importlib,pkgutil
sys.path.insert(0,'/home/user/trade-app'); sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from mt5_ea.live import registry as REG, eas as EP
from mt5_ea.live.core import to_space,from_space
from mt5_ea.live.runner import compute_symbol
from mt5_ea.live.report import ok_sig
OLD=pd.Timestamp('2000-01-01')
def shift(x):
    if isinstance(x,pd.Timestamp) and x.year>=2026: return OLD
    if isinstance(x,dict): return {k:shift(v) for k,v in x.items()}
    return x
ch=[]
for mi in pkgutil.iter_modules(EP.__path__):
    m=importlib.import_module('mt5_ea.live.eas.'+mi.name)
    for n in dir(m):
        if n!='NEVER' and n.isupper() or n.startswith('_') and n[1:].isupper():
            v=getattr(m,n)
            if isinstance(v,(pd.Timestamp,dict)):
                w=shift(v)
                if repr(w)!=repr(v): setattr(m,n,w); ch.append(mi.name+'.'+n)
from mt5_ea.live.eas import rt as RT_
D_=RT_.run_switch.__defaults__; RT_.run_switch.__defaults__=tuple(shift(v) for v in D_); assert RT_.run_switch.__defaults__!=D_
S,a,b,tag=sys.argv[1:5]; f={'XAUUSD':'GOLD','XAGUSD':'SILVER'}.get(S,S)
d=pd.read_csv(f'ub/{f}.csv.gz').iloc[:,:5]; d.columns=list('tohlc'); d['t']=pd.to_datetime(d.t).astype('datetime64[us]')
full=d.copy()
if S=='XAGUSD':
    z=pd.read_csv('ub/xag.zip',dtype={'<TIME>':str,'<DTYYYYMMDD>':str}); t=pd.to_datetime(z['<DTYYYYMMDD>']+z['<TIME>'].str.zfill(4),format='%Y%m%d%H%M').dt.tz_localize('UTC').dt.tz_convert('Europe/Athens').dt.tz_localize(None).astype('datetime64[us]')
    z=pd.DataFrame(dict(t=t,o=z['<OPEN>'],h=z['<HIGH>'],l=z['<LOW>'],c=z['<CLOSE>'])); x0=pd.Timestamp('2018-09-01'); d=pd.concat([z[z.t<x0],d[d.t>=x0]]).drop_duplicates('t').sort_values('t')
# drop the daily-only stretch before real M15
n=d.groupby(d.t.dt.normalize()).size(); r=n.rolling(20).median(); i=r[r<40].index; 
if len(i): d=d[d.t>i[-1]]
START=pd.Timestamp(a); keys=[k for k in open('ub/keys.txt').read().split() if k.endswith('@'+S)]
warm=900; d=d[(d.t>=START-pd.Timedelta(days=warm))&(d.t<pd.Timestamp(b)+pd.Timedelta(days=150))].reset_index(drop=True)
warm=max((START-d.t.iat[0]).days,(100 if S in('BTCUSD',) else 200)); w1=None
for z in 'ohlc': d[z]=to_space(S,d[z].to_numpy())
if S=='USDJPY':
    w1=full.set_index('t').resample('W-SUN',label='left',closed='left').agg(dict(o='first',h='max',l='min',c='last')).dropna().reset_index()
    for z in 'ohlc': w1[z]=to_space(S,w1[z].to_numpy())
t0=time.time(); out=[]
res=compute_symbol(S,d,warm,keys,w1)
for k,r in res.items():
    tr=r['trades']
    if len(tr)==0: continue
    for _,z in tr.iterrows():
        t=pd.Timestamp(z['t'])
        if not(START<=t<pd.Timestamp(b)) or not ok_sig(k,t): continue
        s=next((z[c] for c in('stop0','sl0','sl') if c in z and pd.notna(z[c])),None)
        out.append(dict(key=k,sym=S,t=t,side=int(z['side']),entry=float(from_space(S,[z['entry']])[0]),sl=None if s is None else float(from_space(S,[s])[0]),exit=float(from_space(S,[z['exit']])[0]) if pd.notna(z.get('exit')) else None,exit_t=pd.Timestamp(z['exit_t']) if pd.notna(z.get('exit_t')) else None,R=float(z['R'])))
pd.DataFrame(out).to_pickle(f'ubt/{S}_{tag}.pkl'); print(S,tag,'bars',len(d),d.t.iat[0].date(),'warm',warm,'keys',len(keys),'n',len(out),round(sum(o['R'] for o in out if o['R']==o['R']),1),f'{time.time()-t0:.0f}s',ch if S=='EURUSD' else '',flush=True)
