from cl import *
hol=set(__import__('trig').USH) if hasattr(__import__('trig'),'USH') else set()
q=cser('NASDAQ100','America/New_York',16); q=q[[x.date() not in hol or x.date() in(dt.date(2025,1,9),) for x in q.index]]
def lag(s): k=np.array([x.date() for x in s.index]); return {x:s.values[np.searchsorted(k,x)-1] for x in C}
r=q.pct_change(); act={'H':{(x.date,x.dir) for x in A[(A.strategy=='H')&(A.pair=='NASDAQ100')&(A.date<=L1)].itertuples()},'G5':{(x.date,x.dir) for x in A[(A.strategy=='G5')&(A.date<=L1)].itertuples()}}
for n in('H','G5'):
    o=[]
    for w in(20,30,40,50,60,75,90,100,0):
        for sh in(0,1):
            z=lag(r/r.rolling(w).std().shift(sh)) if w else lag(r*100)
            for th in (np.arange(1.2,2.6,.05)):
                f={(x,'sell' if z[x]>0 else 'buy') for x in C if abs(z[x])>=th}; a=act[n]; o.append((round(2*len(f&a)/(len(f)+len(a)),3),len(f&a),len(f),len(a),f'σ{w}' if w else '%','前日まで' if sh else '当日込み',round(th,2)))
    o.sort(key=lambda t:-t[0]); print(n,*o[:6],sep='\n  ')
z=lag(r/r.rolling(60).std().shift(1)); print('H 境目',sorted([(round(abs(z[x]),2),str(x),(x,'sell' if z[x]>0 else 'buy') in act['H']) for x in C if 1.8<abs(z[x])<2.25]))
print('G5 境目と例外',[(str(x),round(z[x],2),'取引' if any(x==a for a,_ in act['G5']) else '-') for x in C if (abs(z[x])>=1.4)!=any(x==a for a,_ in act['G5']) or 1.35<abs(z[x])<1.6])
