exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
res=[]
for name,a,b in WIN:
    seen=set()
    for k in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=HJ[k]
        for v in (1,-1):
            d=dbl(v,t,240)
            if not d: continue
            u=uview(t-241)
            if u!=-v: continue
            nx=[e for e in EV if t-480<=e[0]<=t+2*1440]
            res.append(dict(when=f(t),目線=('買' if u>0 else '売'),形=d.split('（')[0],その後2日=('様子見' if nx and nx[0][1]==0 else ('反対' if nx and nx[0][1]==v else 'そのまま'))))
X=pd.DataFrame(res); print(X.to_string(index=False)); print(X['その後2日'].value_counts())
def fortdist(v,t):
    S=st('H4',t); j=MJ.searchsorted(t,'right')-1
    return round(v*(Mc[j]-S[2])/a4(t),1) if S[1]==v and S[2] is not None else np.nan
F=[]
for r in res:
    t=[HJ[k] for k in range(len(HJ)) if f(HJ[k])==r['when']][0] if False else None
X['t']=[int(pd.Timestamp('20'+w).value//60_000_000_000) for w in X.when]
X['v']=X['目線'].map({'買':1,'売':-1})
X['H4ダウ同じ']=[st('H4',t)[1]==v for t,v in zip(X.t,X.v)]
X['砦まで']=[fortdist(v,t) for t,v in zip(X.t,X.v)]
X['日足同じ']=[st('D1',t)[1]==v for t,v in zip(X.t,X.v)]
X['日足更新']=[env(v,t)['d1waves'] for t,v in zip(X.t,X.v)]
X['加熱']=[env(v,t)['heat'] for t,v in zip(X.t,X.v)]
X['ネックまでの深さ']=0
print(X[['when','目線','その後2日','H4ダウ同じ','砦まで','日足同じ','日足更新','加熱']].to_string(index=False))
print(X.assign(chg=X['その後2日']!='そのまま').groupby('chg')[['H4ダウ同じ','砦まで','日足同じ','日足更新','加熱']].mean().round(2))
