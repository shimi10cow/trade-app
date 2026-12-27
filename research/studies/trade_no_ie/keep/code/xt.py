from xq0 import L
from uni import M1
import pandas as pd
d0=L('USDJPY','M1')['2024-11':]; a=M1['USD/JPY'].close
for nm,tz,h in(('米国の夏時間',"America/New_York",7),('欧州の夏時間','Europe/Helsinki',0)):
    d=d0.copy(); d.index=(d.index-pd.Timedelta(hours=h)).tz_localize(tz,ambiguous='NaT',nonexistent='NaT'); d=d[d.index.notna()]; d.index=d.index.tz_convert('UTC'); j=pd.concat([d.close,a],axis=1,join='inner'); j.columns=['x','o']; f=(j.x-j.o)*100
    print(nm,'相関',round(j.x.diff().corr(j.o.diff()),4),'差 中央/95/99%',f.abs().quantile([.5,.95,.99]).round(2).tolist(),'差>10pipsの日',sorted({str(x)[:10] for x in f[f.abs()>10].index})[:40].__len__())
u=L('USDJPY','M15'); 
for n in('USDJPY','EURUSD','GBPUSD','GBPJPY','AUDUSD','EURAUD','US100'):
    x=L(n,'M15'); c=x.groupby([x.index.year,x.index.month]).size(); print(n,'1か月1500本未満(2016〜)',[f'{y}-{m}:{v}' for (y,m),v in c.items() if v<1500 and y>=2016][:34])
