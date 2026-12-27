from xq0 import L
import pandas as pd
for n in('USDJPY','EURUSD','USDCHF','US100'):
    m,q=L(n,'M1')['2025':],L(n,'M15')['2025':]; g=m.spread.groupby(m.index.floor('15min')).agg(['min','median','max','first']); j=g.join(q.spread.rename('q'),how='inner'); print(n,'M15の記録=1分足の最小',round((j.q==j['min']).mean(),2),'=最初',round((j.q==j['first']).mean(),2),'平均 M15/1分足中央/1分足最大',j[['q','median','max']].mean().round(1).tolist())
    h=m.index.tz_localize('Europe/Helsinki',ambiguous='NaT',nonexistent='NaT').tz_convert('Asia/Tokyo'); s=m.spread.groupby(h.hour).median(); print('   JST時間別の中央(point)',{int(k):v for k,v in s.items()})
