import pandas as pd,numpy as np,pickle
S,mk,seen,cal=pickle.load(open('work/ser.pkl','rb'))
d=pd.read_csv('work/trades.csv'); d=d[d.pair.notna()]; d['date']=pd.to_datetime(d.date.str[:10]).dt.date; d['r']=d.lot/d.day_start_balance*1e6
FT={}
for p,s in S.items():
    s=s.copy(); a=(s.h-s.l).rolling(14).mean().shift(1)
    f=pd.DataFrame(index=s.index); pc=s.c.shift(1)
    f['r1']=(pc-s.c.shift(2))/a; f['r2']=(s.c.shift(2)-s.c.shift(3))/a; f['r5']=(pc-s.c.shift(6))/a; f['r20']=(pc-s.c.shift(21))/a
    f['ma20']=(pc-s.c.rolling(20).mean().shift(1))/a; f['rng1']=((s.h-s.l)/a.shift(0)).shift(1)
    f['pos20']=(pc-s.l.rolling(20).min().shift(1))/(s.h.rolling(20).max()-s.l.rolling(20).min()).shift(1)
    f['pos1']=((s.c-s.l)/(s.h-s.l)).shift(1); f['today']=(s.c-s.o)/a; f['brkH']=((s.h>s.h.shift(1))).astype(float); f['brkL']=((s.l<s.l.shift(1))).astype(float); f['gap']=(s.o-pc)/a; f['c']=pc;f['atr']=a
    FT[p]=f
pickle.dump(FT,open('work/ft.pkl','wb'))
G={'USDJPY.63':('USD/JPY',.58,.7),'USDJPY.31':('USD/JPY',.29,.34),'USDCHF.31':('USD/CHF',.29,.34),'AUDUSD.45':('AUD/USD',.4,.5),'EURJPY.14':('EUR/JPY',.12,.15),'GBPJPY.12':('GBP/JPY',.1,.13),'GBPUSD.12':('GBP/USD',.108,.13),'GBPUSD.23':('GBP/USD',.2,.26),'NAS.19':('NASDAQ100',.1,.3)}
def grp(k):
    p,a,b=G[k]; x=d[(d.pair==p)&(d.r>a)&(d.r<b)]
    return x
if __name__=='__main__':
    pd.set_option('display.width',250); np.random.seed(0)
    for k in G:
        x=grp(k); f=FT[G[k][0]]
        print('==',k,len(x),'win',round((x.pl>0).mean(),2),'PL',x.pl.sum()); 
        for s in('buy','sell'):
            y=x[x.dir==s]; 
            if len(y)<3: continue
            q=f.reindex(y.date)
            print(' ',s,len(y),'wd',np.bincount([t.weekday() for t in y.date],minlength=5),'| med:',' '.join(f'{c}={q[c].median():.2f}' for c in f.columns if c not in('c','atr')),'| sign r1>0',round((q.r1>0).mean(),2))
        b=f[f.index>=cal[43]]; print('  base | ',' '.join(f'{c}={b[c].median():.2f}' for c in f.columns if c not in('c','atr')))
