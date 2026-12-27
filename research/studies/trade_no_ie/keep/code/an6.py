import pandas as pd,numpy as np
x=pd.read_pickle('work/x.pkl')
A=pd.read_csv('work/trades.csv')
def fam(r):
    p,s,k=r.pair,r.dir,r.r
    j=lambda a,b:a<=k<b
    if p=='NASDAQ100' or (p in('USD/JPY',) and j(.08,.12)): return 'H 株急変の逆張り'
    if p=='USD/JPY' and j(.29,.34): return 'A 五十日 買い' if s=='buy' else 'B 五十日/月末 売り'
    if p=='USD/JPY' and j(.58,.7): return 'G ドル円大口(条件不明)'
    if p=='USD/CHF' and j(.29,.34): return 'E 月末前日 ドルフラン売り'
    if j(.17,.208) : return 'I 複数ペア同時(比率0.20)'
    if p=='EUR/USD' and j(.25,.3) or p=='GBP/USD' and j(.22,.26) or p=='AUD/USD' and j(.208,.25): return 'F ドル買い3点セット'
    if p=='GBP/USD' and j(.108,.13): return 'J ポンド下落追随'
    if p=='EUR/JPY': return 'K ユーロ円逆張り'
    if p=='EUR/USD' and s=='sell' and j(.08,.12) or p=='GBP/USD' and s=='sell' and j(.08,.108) and r.date.weekday()==4 and r.date.day>7 and r.date not in LBD: return 'C 金曜 ユロドル・ポンドル売り'
    if r.date in LBD: return 'D 月末リバランス'
    if p=='USD/CHF' and j(.08,.12): return 'H 株急変の逆張り'
    return 'Z その他'
import pickle,datetime as dt
cal=pickle.load(open('work/ser.pkl','rb'))[3]
LBD={max(t for t in cal if t.year==2026 and t.month==m) for m in range(1,13)}
x['fam']=x.apply(fam,axis=1)
def st(y):
    w=y.pl[y.pl>0].sum(); l=-y.pl[y.pl<=0].sum(); dd=y.groupby('date').pl.sum()
    return pd.Series(dict(n=len(y),days=y.date.nunique(),win=round((y.pl>0).mean()*100),pl=int(y.pl.sum()),pf=round(w/l,2),t_day=round(dd.mean()/dd.std()*len(dd)**.5,2),pl_ex_best3days=int(y.pl.sum()-dd.nlargest(3).sum())))
print(x.groupby('fam').apply(st,include_groups=False).to_string())
print(x[x.fam=='Z その他'].groupby(['pair','dir']).size())
tot=A.pl.sum(); a=A.copy(); a['date']=a.date.str[:10]; dd=a.groupby('date').pl.sum().sort_values(ascending=False); print('total',tot,'top5 days',dd.head(5).to_dict(),dd.head(5).sum()/tot,'worst',dd.tail(3).to_dict())
eq=3099795+a.groupby('date').pl.sum().cumsum(); print('maxDD% daily',((eq/eq.cummax()-1).min()*100).round(1),eq.idxmin(),(eq/eq.cummax()-1).idxmin())
w=a.pl[a.pl>0];l=a.pl[a.pl<=0];print('PF',w.sum()/-l.sum(),'avgW',w.mean(),'avgL',l.mean(), 'ret',tot/3099795)
x.to_pickle('work/xf.pkl')
