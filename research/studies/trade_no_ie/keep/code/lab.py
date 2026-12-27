from trig import *
NC=DY['NASDAQ100'].c
def lab(r):
    p,s,k,d=r.pair,r.dir,r.r,r.date
    if not isinstance(p,str): return '? 画面に写っていない'
    if not k==k: return '? 画面に写っていない'
    j=lambda a,b:a<=k<b; gx=gb((10,15,20,25))
    if p=='NASDAQ100': return 'H'
    if .18<k<.212: return 'S'
    if p==UJ:
        if j(.08,.112): return 'H'
        if j(.29,.36):
            if s=='sell': return 'B'
            if d in gx: return 'A'
            if d.month==12 and d.day>=16: return 'A4'
            if d.weekday()==2: return 'A2'
            return 'A3'
        if s=='sell': return 'G1' if d in JPH|USH else 'G3' if d in lastFri and not NC.pct_change().shift(1).get(d,0)>.0214 else 'G5'
        if d in aft: return 'G2'
        return 'G4' if d in T(-3) else 'G5'
    if p=='AUD/USD' and j(.4,.56): return 'G6'
    if p=='USD/CHF' and j(.3,.36): return 'E'
    if p=='EUR/JPY': return 'K1' if s=='buy' else 'K2'
    if p=='GBP/JPY': return 'L'
    if p=='GBP/USD' and s=='sell' and j(.112,.165): return 'J'
    if j(.212,.36): return 'F'
    if d in T(-1): return 'D' if (p=='GBP/USD' and k>.0785) or (p=='AUD/USD' and k>.0955) or (p=='USD/CHF' and k>.0785) else 'N2'
    if d in D('NASDAQ100','buy',.1,.3)|D('NASDAQ100','sell',.1,.3) and p=='USD/CHF' and k>.0945: return 'H'
    if p in('EUR/USD','GBP/USD') and s=='sell' and j(.0785,.112): return 'C'
    if p in('GBP/USD','AUD/USD') and s=='sell': return 'N'
    if p in('EUR/USD','USD/CHF'): return 'M'
    return 'Z'
A['strategy']=A.apply(lab,axis=1); pickle.dump(A,open('w25/lab.pkl','wb'))
if __name__=='__main__':
    def st(g): return pd.Series(dict(n=len(g),win=round((g.pl>0).mean()*100),pl=int(g.pl.sum()),avg_pips=round(g.pips.mean(),1)))
    t=A.groupby(['strategy','yr']).apply(st,include_groups=False).unstack('yr'); print(t.to_string())
    print(A.groupby('yr').size(), A[A.strategy=='Z'][['date','pair','dir','r']])
