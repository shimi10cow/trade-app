import pandas as pd,numpy as np
d=pd.read_csv('ffcal/ff.csv',usecols=['DateTime','Currency','Impact','Event'],dtype=str); print(len(d),d.Impact.value_counts().to_dict()); d['t']=pd.to_datetime(d.DateTime,utc=True,errors='coerce'); print('時刻なし',d.t.isna().sum()); d=d[d.t.notna()&(d.t>='2011-01-01')]
h=d[d.Impact.str.contains('High',na=False)&d.Currency.isin(['USD','EUR','GBP','JPY','AUD','CHF','All'])].drop_duplicates(['t','Currency','Event']); print(len(h),h.t.min(),h.t.max(),h.groupby(h.t.dt.year).size().to_dict())
for n,z,k in(('Non-Farm Employment Change','America/New_York','USD'),('Federal Funds Rate','America/New_York','USD'),('Main Refinancing Rate','Europe/Berlin','EUR'),('CPI m/m','America/New_York','USD'),('Official Bank Rate','Europe/London','GBP')):
    x=h[(h.Event==n)&(h.Currency==k)]; l=x.t.dt.tz_convert(z); print(n,len(x),l.dt.strftime('%H:%M').value_counts().head(5).to_dict(),'年別',x.groupby(x.t.dt.year).size().to_dict())
    b=l[(l.dt.strftime('%H:%M')!=l.dt.strftime('%H:%M').mode()[0])]; print('   ずれ例',[str(v) for v in b.head(6)])
print(h.Event.value_counts().head(30).to_dict()); h[['t','Currency','Event']].to_pickle('ffh.pkl')
