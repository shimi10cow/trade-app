from cl import *
def sig(ct,m,kd,n,sh):
    tz,h=CT[ct]; X={q:np.log(cser(q,tz,h)) for q in m}; v=sum(s*X[q].diff(kd)/(X[q].diff().rolling(n).std().shift(sh)*kd**.5) for q,s in m.items())/len(m); x=v.shift(1).reindex(Ci); return dict(zip(C,x.values))
st={}; [st.setdefault(r.date,set()).add(r.strategy) for r in A.itertuples()]
def show(t,v,s,th,base):
    a=TG[t][0]; f={c for c in base if s*v[c]>=th}; W='月火水木金'
    print(t,'的中',len(f&a),'発火',len(f),'実際',len(a),'曜日 的中/発火',{W[w]:f"{sum(c.weekday()==w for c in f&a)}/{sum(c.weekday()==w for c in f)}" for w in range(5)})
    print('  余分',[(str(c)[2:],W[c.weekday()],round(v[c],2),''.join(sorted(x+' ' for x in st.get(c,())))) for c in sorted(f-a)]); print('  漏れ',[(str(c)[2:],W[c.weekday()],round(v[c],2)) for c in sorted(a-f)])
show('J',sig('NY16',SG['GBP'],1,60,1),-1,.88,C); show('K1全',sig('JST31',{'GBP/JPY':1},3,14,1),-1,1.44,C); show('K2',sig('NY16',SG['EUR'],3,60,1),1,1.0,C)
show('F4',sig('NY17',{'EUR/USD':1},1,60,1),-1,1.8,norm-au); show('M',sig('JST31',SG['USD'],1,60,0),1,1.41,C)
