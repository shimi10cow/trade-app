from xq0 import L
import pandas as pd,glob
u=L('USDJPY','M1'); c=u['2018-01':'2018-12'].groupby(lambda x:x.strftime('%Y-%m')).size(); print('USDJPY M1 2018',c.to_dict())
c=u.groupby(lambda x:x.strftime('%Y-%m')).size(); print('ほか少ない月',{k:int(v) for k,v in c.items() if v<25000})
for n in 'USDJPY EURUSD GBPUSD AUDUSD USDCHF EURJPY GBPJPY EURGBP EURAUD US100'.split():
    x=L(n,'M15'); c=x.groupby(lambda t:t.strftime('%Y-%m')).size(); bad=[k for k,v in c.items() if v<1700 and k!='2026-12']; print(n,'粗い月',len(bad),bad[:1],bad[-1:]); s=x[x.spread>0]; print('   スプレッド記録の開始',s.index[0] if len(s) else None, '2018以前の0の割合',round((x[:'2018-09'].spread==0).mean(),2))
