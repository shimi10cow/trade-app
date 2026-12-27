from uni import M1
import pandas as pd,numpy as np
_d=M1['NASDAQ100']; _i=_d.index.as_unit('ns').asi8; _c=_d.close.values
def _p(x,m): t=(pd.Timestamp(x)+pd.Timedelta(minutes=m)).tz_localize('America/New_York').tz_convert('UTC').as_unit('ns').value; return _c[np.searchsorted(_i,t-60*10**9,side='right')-1]
def ret(x,s): return s*(_p(x,1095)/_p(x,-420)-1)   # prev 17:00 NY last price -> next session 18:15 NY (Fri: last price)
if __name__=='__main__':
    g=pd.read_pickle('w25/hn.pkl'); m=np.array([(.82*ret(x,s)-.00008)*b for x,s,b in zip(g.date,g.s,g.day_start_balance)]); bp=(m-g.pl)/g.day_start_balance*1e4; z=g.pl/g.day_start_balance*1e4; mo=np.array([x.weekday()==0 for x in g.date]); ok=np.abs(bp)<np.maximum(2,.03*z.abs()); ok2=np.abs(bp)<np.maximum(5,.1*z.abs())
    print('厳しめ',ok.sum(),'ゆるめ',ok2.sum(),'月曜',ok2[mo].sum(),mo.sum(),'月曜以外',ok2[~mo].sum(),(~mo).sum(),'相関',np.corrcoef(m,g.pl)[0,1].round(3),'合計',round(m.sum()/1e4,1),round(g.pl.sum()/1e4,1),'勝敗一致',(np.sign(m)==np.sign(g.pl)).sum()); print('月曜以外 合計',round(m[~mo].sum()/1e4,1),round(g.pl[~mo].sum()/1e4,1),'相関',np.corrcoef(m[~mo],g.pl[~mo])[0,1].round(3))
