import pandas as pd,os,shutil,glob,sys
from xq0 import L
S='/tmp/claude-0/s/252271532837/scratchpad/'; D=S+'xmw/'
os.makedirs(D+'oa',exist_ok=True); os.makedirs(D+'out',exist_ok=True)
for f in glob.glob(S+'*.py'): 
    t=open(f).read().replace('/home/user/fx_trade_analysis/',D+'out/'); open(D+os.path.basename(f),'w').write(t)
for q in('w25','work','w25g'):
    if not os.path.exists(D+q): shutil.copytree(S+q,D+q,ignore=shutil.ignore_patterns('*.jpg','*.png'))
def utc(d):
    d=d.copy(); d.index=d.index.tz_localize('Europe/Helsinki',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC'); return d[d.index.notna()]
N=dict(USDJPY=1,EURUSD=1,USDCHF=1,US100=1,GBPUSD=0,AUDUSD=0,EURJPY=0,GBPJPY=0,EURGBP=0,EURAUD=0)
for n,m1 in N.items():
    d=utc(L(n,'M1' if m1 else 'M15')); d=d['2024-11-01':]
    if not m1:
        a=d[['open','high','low','close']].copy(); a['close']=a.open; b=d[['close']].copy(); 
        for c in('open','high','low'): b[c]=b.close
        b.index=b.index+pd.Timedelta(minutes=14); d=pd.concat([a,b]).sort_index()
    d=d[['open','high','low','close']]; d.insert(0,'time',d.index.as_unit('s').asi8); d.reset_index(drop=True).to_parquet(D+f"oa/{'NAS100USD' if n=='US100' else n}_all.parquet"); print(n,len(d),pd.to_datetime(d.time.iloc[[0,-1]],unit='s').tolist())
