import pandas as pd,numpy as np,datetime as dt
S=pd.read_pickle('long_tr.pkl'); S=S[[d>=dt.date(2025,1,1) for d in S.date]]
A=pd.read_pickle('xmw2/w25/final.pkl'); A['act']=A.pl/A.day_start_balance*1e6/1e4
i=A.index[(A.date==dt.date(2026,12,17))&(A.pair=='EUR/USD')&(A.strategy=='F')]; A.loc[A.loc[i,'seq'].idxmin(),'strategy']='O'
sp={'USD/JPY':2.2,'EUR/USD':1.6,'GBP/USD':2.4,'AUD/USD':2.2,'USD/CHF':2.1,'EUR/JPY':2.8,'GBP/JPY':3.6,'EUR/GBP':1.6,'EUR/AUD':2.8}
S['our']=[(r.gross-(sp[r.pair] if r.pair in sp else .8/.82))*r.ypp/1e4 for r in S.itertuples()]; S['ourx']=S.pl/1e4
m=S.merge(A[['date','pair','dir','strategy','act']].rename(columns={'strategy':'s'}),on=['date','pair','dir','s'],how='outer',indicator=True)
o=[]
for n,g in list(m.groupby('s'))+[('※6個',m[m.s.isin(list('SHJLN')+['N2'])]),('完全18個',m[~m.s.isin(list('SHJLNM')+['N2'])])]:
    if n=='M':continue
    b=g[g._merge=='both']; e=g[g._merge=='left_only']; k=g[g._merge=='right_only']; o.append((n,len(b)+len(k),len(b),len(e),len(k),b.act.sum(),b.our.sum(),e.our.sum(),k.act.sum(),g.act.sum(),g.our.sum(),g.ourx.sum(),b.act.corr(b.our),(np.sign(b.act)==np.sign(b.our)).mean()*100,(b.act-b.our).abs().median()))
print(pd.DataFrame(o,columns='記号 実際件 一致 余計 漏れ 一致_実際 一致_計算 余計の損益 漏れの損益 実際計 計算計 計算計XMコスト 相関 勝敗一致 誤差中央'.split()).round(2).to_string(index=False))
