from jk import *
W_='月火水木金'; st={}; [st.setdefault(r.date,set()).add(r.strategy) for r in A.itertuples()]
C2=[x for x in DY['EUR/USD'].index if dt.date(2025,1,1)<=x<=dt.date(2026,12,11) and x.weekday()<5]; I2=pd.DatetimeIndex(C2)
def sg(ct,cur,cb,n,w,sh=1,nd=False):
    X=vals(ct); v=0
    for c in cb.split('/'):
        p=X[cur]-X[c]; m=p.diff(n); v=v+(m/m.rolling(w,min_periods=20).std().shift(sh) if nd else m/(p.diff().rolling(w,min_periods=20).std().shift(sh)*n**.5))
    return dict(zip(C2,(v/len(cb.split('/'))).shift(1).reindex(I2).values))
f=lambda v,ds_:[(str(d)[2:],W_[d.weekday()],round(float(v[d]),2),' '.join(sorted(st.get(d,())))) for d in ds_]
def rep(n,v,th,base,act,s=1):
    F={d for d in base if s*v[d]>=th}; a={d for d in act}; print(f'{n}: 的中{len(F&a)} 発火{len(F)} 実際{len(a)}\n   余分',f(v,sorted(F-a)),'\n   漏れ',f(v,sorted(a-F)))
aJ,aK=set(A[A.strategy=='J'].date),set(A[A.strategy=='K1'].date); aO=set(A[A.strategy=='O'].date); aM=set(A[A.strategy=='M'].date); u=set(C2); lim=lambda a:{d for d in a if d in u}
vJ=sg('NY16','GBP','USD/JPY/EUR',1,60); rep('J',vJ,.9,C2,lim(aJ),-1)
vK=sg('NY16','JPY','EUR/GBP/AUD',3,60,1,True); rep('K1',vK,1.43,[d for d in C2 if d.weekday()<4],lim(aK)); vK3=sg('NY16','JPY','EUR/GBP/AUD',3,60); rep('K1(√n)',vK3,1.45,[d for d in C2 if d.weekday()<4],lim(aK))
v6=sg('NY16','USD','EUR',1,60); v9=sg('NY16','USD','EUR',1,90)
rep('O z60>=1.5 木',v6,1.5,[d for d in C2 if d.weekday()==3],lim(aO)); print('木金の上位 z60',sorted([(round(float(v6[d]),2),round(float(v9[d]),2),str(d)[2:],W_[d.weekday()],d in aO) for d in C2 if d.weekday()>2 and v6[d]>1.2],reverse=True)); print('月火水 z60>=1.5',f(v6,[d for d in C2 if d.weekday()<3 and v6[d]>=1.5]))
vM=sg('NY17','USD','EUR/AUD/CHF',1,60,0); rep('M',vM,1.95,C2,lim(aM))
