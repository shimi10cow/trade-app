import io,contextlib
src=open('lr3.py').read().split("for a in J_: run(*a)")[0]; exec(src)
from bt6 import gx,lw
Q=[]  # (rule, pair, lot, series pips by date)
def pip_pnl(p,lot,x,ds): # % of balance per trade
    uj=D['USDJPY']; q=np.array([uj.get(d,np.nan) for d in ds]); 
    if p=='NAS100USD': k=lot*q          # 1 lot = 1 USD/pt -> scaled below
    elif p.endswith('JPY'): k=np.full(len(ds),lot*1000.)
    elif p=='USDCHF': k=lot*10*q/np.array([D['USDCHF'].get(d,np.nan) for d in ds])
    elif p.startswith('EURGBP'): k=lot*10*q*np.array([D['GBPUSD'].get(d,np.nan) for d in ds])
    else: k=lot*10*q
    return x*k/1e6*100
def R1(rule,p,sg,days,tz,a,b,cost,lot):
    ds=[d for d in C if d in days]; s=np.array([sg(d) if callable(sg) else sg for d in ds],float); x=s*(px(p,ds,tz,b)-px(p,ds,tz,a))*P[p]-cost
    Q.append(pd.DataFrame(dict(rule=rule,p=p,d=ds,x=x,r=pip_pnl(p,lot,x,ds))).dropna())
UF=US  # NYSE list
gf={d for d in US if d.weekday()==4 and d.month in(3,4)}; us=US-gf; af={W[ix[max(x for x in W if x<=d)]+1] if d not in ix else W[ix[d]+1] for d in us if d in ix and ix[d]+1<len(W)}
lastF={max(d for d in v if d.weekday()==4) for v in mon.values() if len(v)>5}; bk={d for d in JP}|{dt.date(y,12,31) for y in Y}; bm=[[d for d in v if d not in bk] for v in mon.values() if len(v)>5]; bT=lambda k:{v[-k] for v in bm}
a2=set()
for v in mon.values():
    h=[d for d in v if d not in US]
    if len(v)>5: a2|={d for d in h[-3:] if d.weekday()==2}
g25=set()
for v in mon.values():
    for q in(20,25):
        w=[d for d in v if d.day<=q and d not in JP]
        if w: g25.add(w[-1])
U='USDJPY'
Am={d for d in gt if d.weekday()==0}; R1('A',U,1,gt-Am,JS,-55,590,2.1,.32); R1('A',U,1,Am,JS,430,590,2.1,.32)
R1('A2',U,1,a2-gt,LD,540,1260,2.1,.32); u5=(D[U].pct_change(5)).shift(1); R1('A3',U,1,{d for d in C if d.weekday()==4 and d not in gt and u5.get(d,0)<0 and any((d+dt.timedelta(k)).day%5==0 for k in(3,4))},JS,570,595,2.1,.32)
R1('B',U,-1,g25|bT(1),JS,595,900,2.1,.32)
for p in('EURUSD','GBPUSD'): R1('C',p,-1,{d for d in C if d.weekday()==4 and d.day>7}-lastF,NYT,60,420,2.1,.10)
for p,s in(('GBPUSD',1),('AUDUSD',1),('USDCHF',-1)):
    R1('D',p,lambda d,s=s:s*(1 if mt(d)>0 else -1),T(-1),LD,600,960,2.1,.10); R1('N2',p,s,{d for d in T(-1) if mt(d)>0},LD,840,960,2.1,.06)
R1('E','USDCHF',-1,{d for d in T(-2) if d.weekday()!=4},JS,1320,2040,2.2,.32)
R1('G1',U,-1,bk|us,JS,480,660,2.1,.64); R1('G2',U,1,af,JS,1080,1320,2.1,.64); R1('G3',U,-1,lastF,JS,600,720,2.1,.64); R1('G4',U,1,bT(3),JS,1110,1260,2.1,.64); R1('G6','AUDUSD',1,us,JS,480,780,2.,.47)
for a in J_[:2]: R1('G5',*a[1:],.64)
fz=lambda t:{d for d in C if z20.get(d,0)<=t and nr.get(d,0)<0}
ye={d for d in C if d.month==12 and d.day>=15}
for p,l in(('EURUSD',.28),('GBPUSD',.24)): R1('F①月末3日前',p,-1,T(-3),LD,900,960,2.1,l); R1('F②12月後半',p,-1,ye-T(-3),LD,900,960,2.1,l); R1('F③株安',p,-1,fz(-1.5)-T(-3)-ye,LD,900,960,2.1,l)
R1('F③株安','AUDUSD',-1,fz(-1.5)-T(-3)-ye,LD,900,960,2.,.23)
n5=(D['NAS100USD'].pct_change(5)*100).shift(1); ns={d for d in C if n5.get(d,0)<=-5.5}
R1('N','GBPUSD',-1,ns,LD,900,960,2.1,.05); R1('N','AUDUSD',-1,ns,LD,900,960,2.,.09)
nf={d for d in C if d.weekday()!=4}
for sg,q in((1,f(zn,-1,2)),(-1,f(zn,1,2))): R1('H',U,sg,q&nf,JS,480,1740,2.1,.10); R1('H','USDCHF',sg,q&nf,JS,480,1740,2.2,.10); R1('H','NAS100USD',sg,q,JS,480,1740,3,.19*10 if 0 else .19)
for n_,a,l in(('J',J_[-3],.12),('K1',J_[-2],.142),('K2',J_[-1],.148)): R1(n_,*a[1:],l)
Z=pd.concat(Q); Z['y']=[d.year for d in Z.d]; Z.to_pickle('w25/longrun.pkl')
o=[]
for n_,g in Z[Z.y<2025].groupby('rule'):
    o.append((n_,round(g.d.nunique()/13,1),round(len(g)/13,1),round(g.r[g.r>0].sum()/-g.r[g.r<0].sum(),2),round(g.r.sum()/13,1)))
print(pd.DataFrame(o,columns=['rule','年間日数','年間取引','PF12-24','単利%/年']).to_string())
au=dict(zip(range(2005,2026),[32,66,89,125,101,64,21,34,103,42,85,117,56,51,69,120,31,184,84,66,82])); an=dict(zip(range(2005,2026),[711,744,821,785,671,745,801,762,755,831,779,764,722,779,741,819,766,794,725,832,775]))
y=Z.groupby('y').r.sum(); m=Z.groupby('y').size(); print(pd.DataFrame({'作者%':pd.Series(au),'再現%(S抜き)':y.round(0),'作者取引':pd.Series(an),'再現取引':m}).loc[2012:2025].T.to_string())
yy=y.loc[2012:2024]; av=pd.Series(au).loc[2012:2024]; print('相関',round(np.corrcoef(yy,av)[0,1],2),'順位相関',round(yy.rank().corr(av.rank()),2)); 
pv=Z.pivot_table(index='y',columns='rule',values='r',aggfunc='sum').loc[2012:2024]; print('ルール別 年次相関',pv.corrwith(av).round(2).sort_values().to_dict())
