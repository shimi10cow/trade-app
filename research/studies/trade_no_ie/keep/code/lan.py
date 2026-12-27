import pandas as pd,numpy as np,datetime as dt
S=pd.read_pickle('long_tr.pkl'); N=pd.read_pickle('long_noq.pkl'); S['y']=[d.year for d in S.date]
def st(g,c='pl'):
    w=g[c]; d=g.groupby('date')[c].sum(); t=d.mean()/d.std()*len(d)**.5 if len(d)>2 else np.nan; e=d.cumsum(); return len(g),(w>0).mean()*100,w[w>0].sum()/-w[w<0].sum(),t,w.sum()/1e4,(e.cummax().clip(lower=0)-e).max()/1e4
def tri(r): 
    w=r.date.weekday()
    if r.s=='A': return 0 if w==0 else (3 if w==3 else 1)*.211
    if r.s=='E': return -(3 if w==2 else 1)*1.551
    if r.s=='K1': return -(3 if w==2 else 1)*.387
    if r.pair=='NASDAQ100': return (-5.05 if r.dir=='buy' else .65)/360*100*(3 if w==0 else 1)
    return 0
S['sw']=[tri(r) for r in S.itertuples()]; S['pls']=(S.net+S.sw)*S.ypp; P=((2011,2018),(2019,2024),(2025,2026)); yrs=(6,6,2); out=[]
for n,g in S.groupby('s'):
    r=st(g); p=[g[(g.y>=a)&(g.y<=b)] for a,b in P]; fx=g[g.pair!='NASDAQ100']; yy=g.groupby('y').pl.sum(); o=g[g.y<2025]; to=st(o)
    out.append(dict(記号=n,件数=r[0],勝率=round(r[1]),PF=round(r[2],2),t=round(r[3],1),t24=round(to[3],1),PF24=round(to[2],2),平均pips=round(fx.net.mean(),1),引前=round(fx.gross.mean(),1),万_11_18=round(p[0].pl.sum()/1e4,1),万_19_24=round(p[1].pl.sum()/1e4,1),万_25_26=round(p[2].pl.sum()/1e4,1),PF1=round(st(p[0])[2],2),PF2=round(st(p[1])[2],2),PF3=round(st(p[2])[2],2),最大DD=round(r[5],1),黒字年=f'{(yy>0).sum()}/{len(yy)}',スワップ込=round(g.pls.sum()/1e4,1),時計補正なし=round(N[N.s==n].pl.sum()/1e4,1)))
O=pd.DataFrame(out).sort_values('t24',ascending=False); O.to_pickle('long_sum.pkl'); print(O.to_string(index=False))
r=st(S); print('全体',[round(x,2) for x in r]); print(S.groupby('y').pl.sum().div(1e4).round(1).to_dict()); 
h=S[S.pair=='NASDAQ100']; print('H内訳',{p:(len(g),[round(g[(g.y>=a)&(g.y<=b)].pl.sum()/1e4,1) for a,b in P],round(st(g[g.y<2025])[3],1)) for p,g in S[S.s=='H'].groupby('pair')},'NASDAQコストを今のポイント幅で',round(((h.gross-h.cost_pt)*h.ypp).sum()/1e4,1))
for n in 'SDFN': print(n,{p:(len(g),[round(g[(g.y>=a)&(g.y<=b)].pl.sum()/1e4,1) for a,b in P],round(st(g[g.y<2025])[3],1)) for p,g in S[S.s==n].groupby('pair')})
f=S[S.s=='F']; print('2011-18のOANDA割合',round((~S[S.y<2019].xm.astype(bool)).mean(),2))
z=S[S.y<2025]; print('2025より前 全体',[round(x,2) for x in st(z)])
