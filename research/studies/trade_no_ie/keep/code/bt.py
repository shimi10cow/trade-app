import pandas as pd,numpy as np,holidays,datetime as dt,json
P={p:pd.read_pickle(f'work/{p}.pkl') for p in('USDJPY','EURUSD','GBPUSD')}
for p,q in P.items(): print(p,q.index[0],q.index[-1],len(q),'years rows',q.groupby(q.index.year).size().to_dict())
Y=range(2011,2027); JPH=set(holidays.JP(years=Y)); USH=set(holidays.NYSE(years=Y))
W=[d.date() for d in pd.bdate_range('2011-04-01','2026-08-11') if (d.month,d.day) not in((1,1),(12,25))]; WS=set(W); ix={d:i for i,d in enumerate(W)}
def back(d):
    while d.weekday()>4 or d in JPH or d not in WS:
        d-=dt.timedelta(1)
        if d<W[0]: return None
    return d
months=sorted({(d.year,d.month) for d in W}); bm={m:[d for d in W if (d.year,d.month)==m] for m in months}; full=[m for m in months if m!=(2026,8)]
gb=lambda L:sorted({b for y,m in months for q in L for b in[back(dt.date(y,m,q))] if b and dt.date(y,m,q)<=W[-1]})
IX={p:P[p].index.asi8//(10**9 if P[p].index.unit=='ns' else 1000 if P[p].index.unit=='ms' else 10**6 if P[p].index.unit=='us' else 1) for p in P}; OP={p:P[p].open.values.astype(float) for p in P};HI={p:P[p].high.values.astype(float) for p in P};LO={p:P[p].low.values.astype(float) for p in P}
def ts(d,tz,mins): 
    return int((pd.Timestamp(d)+pd.Timedelta(minutes=mins)).tz_localize(tz,ambiguous=True,nonexistent='shift_forward').timestamp())
def run(p,days,tz,a,b,sg,cost,sl=None,montz=None):
    m=100 if 'JPY' in p else 1e4; r=[]
    for d in days:
        a_=a
        if a<0 and (d-dt.timedelta(1)) .weekday()==6: a_=montz if montz is not None else a
        t0,t1=ts(d,tz,a_),ts(d,tz,b); i,j=np.searchsorted(IX[p],[t0,t1]); 
        if j>=len(IX[p]) or IX[p][i]-t0>900 or IX[p][j]-t1>900: continue
        e=OP[p][i]; v=sg*(OP[p][j]-e)*m
        if sl:
            adv=(HI[p][i:j].max()-e if sg<0 else e-LO[p][i:j].min())*m
            if adv>=sl: v=-sl
        r.append((d,v-cost,v))
    return pd.DataFrame(r,columns=['d','net','gross'])
T,N='Asia/Tokyo','America/New_York'; L=lambda k:[bm[m][k] for m in full]
fr=[d for d in W if d.weekday()==4]; lfr={max(d for d in bm[m] if d.weekday()==4) for m in full}; C_=[d for d in fr if d.day>7 and d not in lfr]
g=P['GBPUSD'].open; srv=g.copy(); srv.index=(g.index.tz_convert(N)+pd.Timedelta(hours=7)).tz_localize(None); dc=srv.groupby(srv.index.date).last(); dc=dc[[d in WS for d in dc.index]]; r1=(dc.pct_change()*100).shift(1); J_=[d for d in r1.index if r1[d]<-0.34]
aft=sorted({W[i] for h in USH for i in[np.searchsorted(W,h+dt.timedelta(1))] if W[0]<h<W[-1] and i<len(W)})
R={'A 五十日買い(10/15/20/25) 23:05→9:50 JST':run('USDJPY',gb((10,15,20,25)),T,-55,590,1,2.1,None,425),
'A2 同 当日7:05→9:50だけ':run('USDJPY',gb((10,15,20,25)),T,425,590,1,2.1),
'B 20/25日・月末売り 9:55→15:00 JST SL40':run('USDJPY',sorted(set(gb((20,25)))|set(L(-1))),T,595,900,-1,2.4,40),
'C 金曜EURUSD売り NY1→7時':run('EURUSD',C_,N,60,420,-1,1.5),'C 金曜GBPUSD売り NY1→7時':run('GBPUSD',C_,N,60,420,-1,2.4),
'F 月末3日前 EURUSD売り NY10→11時':run('EURUSD',L(-3),N,600,660,-1,1.5),'F 月末3日前 GBPUSD売り NY10→11時':run('GBPUSD',L(-3),N,600,660,-1,2.2),
'J ポンド前日0.34%超下落→売り NY0→3時':run('GBPUSD',J_,N,0,180,-1,2.2),
'G1 日本の祝日 ドル円売り 8→11時':run('USDJPY',sorted(h for h in JPH if h in WS),T,480,660,-1,2.2),
'G2 米祝日の翌日 ドル円買い 18→22時':run('USDJPY',aft,T,1080,1320,1,2.2),
'G3 最終金曜 ドル円売り 10→12時':run('USDJPY',sorted(lfr),T,600,720,-1,2.2),
'G4 月末3日前 ドル円買い 18:30→21時':run('USDJPY',L(-3),T,1110,1260,1,2.2)}
def st(q): 
    if len(q)<2: return '-'
    return f'n{len(q):4d} net{q.net.mean():+6.2f} gross{q.gross.mean():+6.2f} win{(q.net>0).mean()*100:3.0f}% t{q.net.mean()/q.net.std()*len(q)**.5:+5.2f}'
for k,q in R.items():
    q['y']=[d.year for d in q.d]; print('\n'+k); print('  2011-2025',st(q[q.y<2026])); print('  2011-18  ',st(q[q.y<2019]),'| 2019-25',st(q[(q.y>2018)&(q.y<2026)]),'| 2026',st(q[q.y==2026]))
    print('  gross t(11-25) %.2f'%(lambda u:u.gross.mean()/u.gross.std()*len(u)**.5)(q[q.y<2026]),'yearly net',q.groupby('y').net.sum().round(0).astype(int).to_dict())
import pickle;pickle.dump(R,open('work/bt.pkl','wb'))
