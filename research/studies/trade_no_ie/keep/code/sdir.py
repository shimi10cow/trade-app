from s1 import *
# independent direction check: trade dir vs the 3h move, entry hours fixed by first |move|>=.9ATR
n=[0,0]; pl=[0,0]
for (d,p,s),pp in act.items():
    if d not in days: continue
    v=V[p][days.index(d)]; at=tr(p).rolling(14).mean().shift(1).get(d)*mult(p)
    q=[(v[h+8]-v[h+5])/at for h in range(15,24)]; k=int(np.nanargmax(np.abs(q))); same=(q[k]>0)==(s=='buy'); n[not same]+=1
print('最大3h変動と同じ向き / 逆向き',n)
# realised pips vs raw following & fading pips, 72 matched trades
A_=pd.read_pickle('w25/final.pkl'); S=A_[(A_.strategy=='S')&A_.entry_JST_S.notna()]
r=[]
for x in S.itertuples():
    if x.date not in days: continue
    i=days.index(x.date); v=V[x.pair][i]; h=int(x.entry_JST_S); e=min(cap[i],h*60+360)//60; s=1 if x.dir=='buy' else -1; r.append((x.pips,s*(v[e+8]-v[h+8]),np.sign(v[h+8]-v[h+5])*s))
r=np.array(r); print('件数',len(r),'実際の売買方向×値幅との相関',np.corrcoef(r[:,0],r[:,1])[0,1].round(3),'直前3hと同方向の割合',(r[:,2]>0).mean().round(3))
