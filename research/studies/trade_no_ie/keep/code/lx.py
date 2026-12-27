# merged long history (no strategy is run): XM where the month is complete, OANDA 5-min mid otherwise. UTC index.
import pandas as pd,glob,sys
from multiprocessing import Pool
from xq0 import L
def utc(d): d=d.copy(); d.index=d.index.tz_localize('Europe/Helsinki',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC'); return d[d.index.notna()]
def run(n):
    o=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"oa5/{'NAS100USD' if n=='US100' else n}_*"))]).drop_duplicates('time').sort_values('time'); o.index=pd.to_datetime(o.time,unit='s',utc=True); o=o[['open','high','low','close']]
    tf='M1' if n=='USDJPY' else 'M15'; x=utc(L(n,tf)); full=25000 if tf=='M1' else 1700
    mk=lambda i:i.strftime('%Y-%m'); xm=mk(x.index); c=pd.Series(1,xm).groupby(level=0).size(); last=c.index.max(); good={k for k,v in c.items() if v>=full or k==last}
    om=pd.Series(1,mk(o.index)).groupby(level=0).size(); a=x[[k in good for k in xm]].assign(src='XM'); b=o[[k not in good for k in mk(o.index)]].assign(src='OANDA',spread=float('nan')); d=pd.concat([a[['open','high','low','close','spread','src']],b]).sort_index(); d.to_parquet(f'lx/{n}.parquet')
    q=o[o.index.minute%15==0].open; j=pd.concat([utc(L(n,'M15')).open,q],axis=1,join='inner'); j.columns=['x','o']; j=j[[k in good for k in mk(j.index)]] if len(j) else j
    pip=1 if n=='US100' else .01 if n.endswith('JPY') else .0001; f=((j.x-j.o)/pip); r=((j.x.diff(16)-j.o.diff(16))/pip).abs(); days=pd.Series(d.index.tz_convert('America/New_York').normalize()).drop_duplicates(); wd={x.date() for x in days if x.weekday()<5}; miss=[str(z.date()) for z in pd.bdate_range('2011-10-03','2026-12-24') if z.date() not in wd and (z.month,z.day) not in((12,25),(1,1))]
    lo=[k for k,v in om.items() if k in set(mk(b.index)) and v<4500]
    return n,len(good),len(set(mk(b.index))),str(b.index[-1])[:7] if len(b) else '',f'4時間の値動きの差 中央{r.median():.2f} 95%{r.quantile(.95):.2f}',f'OANDAで埋めた月で本数が少ない月{len(lo)} {lo[:4]}',f'丸ごと欠けた平日{len(miss)} {miss[:12]}'
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(run,'USDJPY EURUSD GBPUSD AUDUSD USDCHF EURJPY GBPJPY EURGBP EURAUD US100'.split()): print(*r,sep=' | ',flush=True)
