import pandas as pd
for n in 'USDJPY EURUSD GBPUSD USDCHF EURJPY GBPJPY EURGBP'.split():
    d=pd.read_parquet(f'lx/{n}.parquet'); a,b=pd.Timestamp('2012-02-29 23:00',tz='UTC'),pd.Timestamp('2012-03-01 23:00',tz='UTC')
    o=pd.concat(pd.read_parquet(f'oa5/{n}_2012_{m}.parquet') for m in('02','03')).drop_duplicates('time'); o.index=pd.to_datetime(o.time.values,unit='s',utc=True); d0=d[(d.index>a)&(d.index<b)]; o=o[(o.index>a)&(o.index<b)][['open','high','low','close']].assign(spread=float('nan'),src='OANDA')
    if len(d0)<5: d=pd.concat([d,o]).sort_index(); d.to_parquet(f'lx/{n}.parquet')
    print(n,'追加',len(o),'元',len(d0),'重複',d.index.duplicated().sum(),d.index[0],d.index[-1])
s={}
for n in 'USDJPY EURUSD GBPUSD AUDUSD USDCHF EURJPY GBPJPY EURGBP EURAUD US100'.split():
    d=pd.read_parquet(f'lx/{n}.parquet',columns=['spread','src','close']); z=d[d.src=='XM']; pt=100 if n=='US100' else 10; m=z.spread.groupby(z.index.year).median()/pt; r=z[z.index>='2019-01-15']; s[n]=m.round(1).dropna().to_dict(); print(n,'2019以降スプレッド記録あり',round(r.spread.notna().mean(),3),'年ごとの中央(pips/pt)',s[n],'XM最初',z.index[0].date(),'NaN close',d.close.isna().sum())
import holidays
for k,h in(('日本',holidays.JP(years=range(2011,2027))),('NYSE',holidays.NYSE(years=range(2011,2027)))): print(k,pd.Series([x.year for x in h]).value_counts().sort_index().to_dict())
