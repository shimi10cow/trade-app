# Long-run of the 24 rules on lx/*.parquet. Same rules as sim.py; writes long_tr.pkl (gross pips + spread cost). No parameter is fitted here.
import pandas as pd,numpy as np,datetime as dt,holidays,collections,pickle,calendar,warnings,sys; warnings.filterwarnings('ignore')
QUIRK='noq' not in sys.argv
UJ,E,G,Au,CH,EJ,GJ,EG,EA,NQ='USD/JPY EUR/USD GBP/USD AUD/USD USD/CHF EUR/JPY GBP/JPY EUR/GBP EUR/AUD NASDAQ100'.split(); PR=[UJ,E,G,Au,CH,EJ,GJ,EG,EA]; b_,s_='buy','sell'
fn=lambda p:'US100' if p==NQ else p.replace('/',''); mult=lambda p:100 if 'JPY' in p else 1 if p==NQ else 1e4
TZ={'JST':'Asia/Tokyo','NY':'America/New_York','LDN':'Europe/London'}
RAW={};TI={};OP={};CL={};SRC={};DY={}
for p in PR+[NQ]:
    d=pd.read_parquet(f'lx/{fn(p)}.parquet'); RAW[p]=d; t=d.index.as_unit('s').asi8; xm=(d.src=='XM').values; dur=np.where(xm,0 if p==UJ else 14,4)*60
    m=dur>0; tt=np.concatenate([t,(t+dur)[m]]); op=np.concatenate([d.open.values,d.close.values[m]]); cc=np.concatenate([np.where(m,d.open.values,d.close.values),d.close.values[m]]); x2=np.concatenate([xm,xm[m]]); o=np.argsort(tt,kind='stable'); TI[p],OP[p],CL[p],SRC[p]=tt[o],op[o],cc[o],x2[o]
    k=(d.index.tz_convert(TZ['NY'])+pd.Timedelta(hours=7)).tz_localize(None).normalize(); g=d.groupby(k).agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last')); g=g[g.index.dayofweek<5]; g.index=[x.date() for x in g.index]; DY[p]=g
def ts(days,tz,m): return (pd.DatetimeIndex(days)+pd.to_timedelta(m,unit='m')).tz_localize(TZ[tz],ambiguous=np.ones(len(days),bool),nonexistent='shift_forward').tz_convert('UTC').as_unit('s').asi8
def at_open(p,t): k=np.clip(np.searchsorted(TI[p],t),0,len(TI[p])-1); v=OP[p][k].astype(float); v[np.abs(TI[p][k]-t)>1200]=np.nan; return v,k
def last(p,t): return CL[p][np.maximum(np.searchsorted(TI[p],t-60,side='right')-1,0)]
Y0,Y1=2011,2026; Y=range(Y0-1,Y1+2); END=dt.date(2026,12,23)
JPH=set(holidays.JP(years=Y))|{dt.date(y,1,k) for y in Y for k in(1,2,3)}; bank=JPH|{dt.date(y,12,31) for y in Y}
USH={d for d,n in holidays.NYSE(years=Y).items()}
import re
us={d for d,n in holidays.NYSE(years=Y).items() if 'Good Friday' not in n and re.search(r"New Year|Martin|Washington's|Presidents|Memorial|Juneteenth|Independence|Labor|Thanksgiving|Christmas",n)}
print('除いた米国の臨時休場など',sorted(str(x) for x in USH-us if x.year>2010 and not(x.month in(3,4)))) 
W=[d.date() for d in pd.bdate_range('2010-12-01','2026-12-31') if (d.month,d.day) not in((1,1),(12,25))]; WS=set(W); C=[d for d in W if dt.date(2011,1,4)<=d<=dt.date(2026,12,24)]; CS=set(C)
YM=[(y,m) for y in range(Y0,Y1+1) for m in range(1,13)]; bd={k:[] for k in YM}; [bd[(d.year,d.month)].append(d) for d in W if (d.year,d.month) in bd]
def back(t):
    while t.weekday()>4 or t in bank or t not in WS: t-=dt.timedelta(1)
    return t
def gb(L):
    o=set()
    for y,m in YM:
        for q in L:
            t=dt.date(y,m,q)
            if (m,q)==(12,25) and t.weekday()<5: continue   # weekday 12/25 is skipped, not shifted
            o.add(back(t))
    return o
T=lambda k:{bd[q][k] for q in YM}; T1,T2,T3=T(-1),T(-2),T(-3)
calF={max(dt.date(y,m,x) for x in range(1,calendar.monthrange(y,m)[1]+1) if dt.date(y,m,x).weekday()==4) for y,m in YM}; lastFri={max(d for d in bd[k] if d.weekday()==4) for k in YM}
bankM={k:[d for d in v if d not in bank] for k,v in bd.items()}; bt=lambda k:{v[-k] for v in bankM.values()}; bt1,bt3=bt(1),bt(3)
aft={next(x for x in W if x>d) for d in us if dt.date(2010,12,30)<d<dt.date(2026,12,24)}
gA=gb((10,15,20,25))|{back(dt.date(y,5,5)) for y in range(Y0,Y1+1)}; gB=gb((20,25)); g5=gb((5,10,15,20,25)); a2={d for k in YM for d in [x for x in bd[k] if x not in USH][-3:] if d.weekday()==2}
bdx=pd.bdate_range('2011-01-03','2026-12-24'); cs=lambda p,h:pd.Series(last(p,ts(bdx,'NY',h*60)),bdx)
q=cs(NQ,16); q=q[[x.date() not in USH or x.date()==dt.date(2025,1,9) for x in q.index]]; kq=np.array([x.date() for x in q.index]); lag=lambda s:{d:(s.values[i-1] if (i:=np.searchsorted(kq,d))>0 else np.nan) for d in C}
nr=lambda x,n:q.rolling(n).count()>=n
lo=lag((q<=q.rolling(20).min()).astype(float)); hi=lag((q>=q.rolling(20).max()).astype(float)); m5=lag(q.pct_change(5)*100)
LEG={'JPY':(UJ,-1),'EUR':(E,1),'GBP':(G,1),'AUD':(Au,1)}; X={'USD':0.}; X.update({c:s*np.log(cs(p,16)) for c,(p,s) in LEG.items()}); I2=pd.DatetimeIndex(C)
def sg(cur,cb,n,w,nd=False):
    v=0
    for c in cb:
        p=X[cur]-X[c]; m=p.diff(n); v=v+(m/m.rolling(w,min_periods=20).std().shift(1) if nd else m/(p.diff().rolling(w,min_periods=20).std().shift(1)*n**.5))
    return dict(zip(C,(v/len(cb)).shift(1).reindex(I2).values))
sJ=sg('GBP',('USD','JPY','EUR'),1,60); sK1=sg('JPY',('EUR','GBP','AUD'),3,60,True); sO=sg('USD',('EUR',),1,90)
Z=[(s*np.log(cs(p,16))) for p,s in((E,1),(EJ,1),(EG,1),(EA,1))]; vv=sum(x.diff(3)/(x.diff().rolling(60).std().shift(1)*3**.5) for x in Z)/4; sK2=dict(zip(C,vv.shift(1).reindex(I2).values))
nq=DY[NQ].c; r1=nq.pct_change(); z_=r1/r1.rolling(60).std().shift(1); kz=np.array(nq.index); zq={d:(z_.values[i-1] if (i:=np.searchsorted(kz,d))>0 else np.nan) for d in C}
def up(d):
    a=nq.values[:np.searchsorted(kz,d)]; f=np.searchsorted(kz,dt.date(d.year,d.month,1)); return a[-1]>nq.values[f-1] if f>0 and len(a) else None
uc=DY[UJ].c; wk=[x.date() for x in pd.bdate_range('2011-01-03','2026-12-31')]; uf=uc.reindex(wk).ffill(); ui={d:i for i,d in enumerate(wk)}; u5=(uc.pct_change(5)).values; ku=np.array(uc.index)
R=collections.defaultdict(set); add=lambda k,d,*q_:[R[k].add((d,p,s)) for p,s in q_]
for d in C:
    w=d.weekday(); z=zq[d]; ye=d.month==12 and d.day>=15; i=np.searchsorted(ku,d); f5=u5[i-1] if i>0 else np.nan
    if d in gA: add('A',d,(UJ,b_))
    elif d in a2: add('A2',d,(UJ,b_))
    elif w==4 and any((d+dt.timedelta(k)).day%5==0 for k in(3,4)) and f5<0: add('A3',d,(UJ,b_))
    if d.month==12 and d.day>=16 and d.day!=30 and d not in g5 and d not in bank and uf.iloc[ui[d]-1]<uf.iloc[ui[d]-6]: add('A4',d,(UJ,b_)); R['A3'].discard((d,UJ,b_))
    if d in gB or d in bt1: add('B',d,(UJ,s_))
    if w==4 and d.day>7 and d not in calF: add('C',d,(E,s_),(G,s_))
    if d in T1:
        u=up(d)
        if u is not None:
            x,y=(b_,s_) if u else (s_,b_); add('D',d,(G,x),(Au,x),(CH,y))
            if u: add('N2',d,(G,b_),(Au,b_),(CH,s_),(EG,s_))
    if d in T2 and w!=4: add('E',d,(CH,s_))
    if d in bank or d in us: add('G1',d,(UJ,s_))
    if d in aft: add('G2',d,(UJ,b_))
    if d in lastFri: add('G3',d,(UJ,s_))
    if d in bt3: add('G4',d,(UJ,b_))
    if d in us: add('G6',d,(Au,b_))
    if z>=1.5 and d not in bank and d not in us: add('G5',d,(UJ,s_))
    if z<=-1.5 and not(d in aft or d in bank or d in us or d in g5 or d in T1): add('G5',d,(UJ,b_))
    if abs(z)>=2: x=s_ if z>0 else b_; add('H',d,(NQ,x),*(() if w==4 else ((UJ,x),(CH,x))))
    if d in T3 or ye: add('F',d,(E,s_),(G,s_))
    if lo[d]==1: add('F',d,(E,s_),(G,s_),(Au,s_))
    if w in(3,4) and sO[d]>=1.75: add('O',d,(E,s_))
    if m5[d]<=-5.1: add('N',d,(G,s_),(Au,s_))
    if d.day>=25 and hi[d]==1: add('L',d,(GJ,b_))
    if sJ[d]<=-.9: add('J',d,(G,s_))
    if w<4 and sK1[d]>=1.4: add('K1',d,(EJ,b_))
    if sK2[d]>=1: add('K2',d,(EJ,s_))
SPT=dict(A=('JST',-55,590),A2=('LDN',540,1260),A3=('JST',570,595),A4=('JST',570,595),B=('JST',595,900),C=('NY',60,420),D=('LDN',600,960),E=('JST',1320,2040),F=('LDN',900,960),O=('JST',1020,1260),G1=('JST',480,660),G2=('JST',1080,1320),G3=('JST',600,720),G4=('JST',1110,1260),G5=('JST',510,750),G6=('JST',480,780),H=('JST',480,1740),J=('NY',0,180),K1=('NY',660,1380),K2=('NY',60,420),L=('LDN',540,1020),N=('LDN',900,960),N2=('LDN',840,960))
# today's average spread by local clock minute, 2025-01 onward; 15-min bars store the bar minimum so scale by the 1-min/15-min ratio of the three pairs that have both
from xq0 import L as XL
def utc(d): d=d['2025-01-01':].copy(); d.index=d.index.tz_localize('Europe/Helsinki',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC'); return d[d.index.notna()].spread
pt=lambda p:.01 if p==NQ else .1; S15={p:utc(XL(fn(p),'M15'))*pt(p) for p in PR+[NQ]}; S1={p:utc(XL(fn(p),'M1'))*pt(p) for p in(UJ,E,CH,NQ)}
def tab(s,tz,st): i=s.index.tz_convert(TZ[tz]); k=(i.hour*60+i.minute); w=i.dayofweek<5; return s[w].groupby(k[w]).mean()
Q1={(p,z):tab(S1[p],z,1) for p in S1 for z in TZ}; Q15={(p,z):tab(S15[p],z,15) for p in S15 for z in TZ}
def spr(p,tz,m):
    m%=1440
    if p in S1: return float(Q1[p,tz].get(m,Q1[p,tz].median()))
    b=m//15*15; r=np.mean([Q1[x,tz][m]/Q15[x,tz][b] for x in(UJ,E,CH)]); return float(Q15[p,tz][b]*r)
avS={}
for p in PR:
    i=S15[p].index.tz_convert(TZ['LDN']); w=(i.hour>=8)&(i.hour<=20)&(i.dayofweek<5); rr=np.mean([S1[x][(S1[x].index.tz_convert(TZ['LDN']).hour>=8)&(S1[x].index.tz_convert(TZ['LDN']).hour<=20)].mean()/S15[x][(S15[x].index.tz_convert(TZ['LDN']).hour>=8)&(S15[x].index.tz_convert(TZ['LDN']).hour<=20)].mean() for x in(UJ,E,CH)]); avS[p]=float(S15[p][w].mean()*rr) if p not in S1 else float(S1[p][(lambda j:(j.hour>=8)&(j.hour<=20)&(j.dayofweek<5))(S1[p].index.tz_convert(TZ['LDN']))].mean())
uh=[(dt.date(y,3,1)+dt.timedelta((6-dt.date(y,3,1).weekday())%7+7),max(dt.date(y,3,x) for x in range(25,32) if dt.date(y,3,x).weekday()==6)) for y in range(Y0,Y1+1)]
def quirk(d): a,b=uh[d.year-Y0]; return QUIRK and a<d<b
rows=[]; cost_tab=[]; miss=collections.Counter()
for n,(tz,a,b) in SPT.items():
    for p in sorted({x[1] for x in R[n]}):
        ev=sorted(x for x in R[n] if x[1]==p); ds=[x[0] for x in ev]
        if p==NQ:
            e=last(p,ts(ds,'NY',-420)); x_=last(p,ts(ds,'NY',1095)); px_now=float(nq.iloc[-250:].mean()); sp_=float(S1[NQ].mean())
            for (d,_,s),u,v in zip(ev,e,x_): g=(1 if s==b_ else -1)*(v/u-1)*1e4; rows.append((d,p,s,n,g,sp_/px_now*1e4,u,True,sp_/u*1e4))
            cost_tab.append((n,p,'NY17:00',round(sp_,2),round(sp_,2))); continue
        ex=np.array([60 if tz!='NY' and quirk(d) else 0 for d in ds]); en_=np.array([430 if n=='A' and d.weekday()==0 else a for d in ds])
        t0=ts(ds,tz,en_+ex); t1=ts(ds,tz,b+ex); u,k0=at_open(p,t0); v,k1=at_open(p,t1); c0={m:spr(p,tz,m) for m in set(en_)}; cx=spr(p,tz,b); cost_tab.append((n,p,tz,round(c0[a],2),round(cx,2)))
        if n=='B': D=RAW[p]; ti=D.index.as_unit('s').asi8; H_=D.high.values
        for j,(d,_,s) in enumerate(ev):
            g=(1 if s==b_ else -1)*(v[j]-u[j])*mult(p); xm=bool(SRC[p][k0[j]]); ce=c0[en_[j]]; co=(ce if s==b_ else cx) if xm else (ce+cx)/2
            if g!=g: miss[n]+=1; continue
            if n=='B' and (H_[np.searchsorted(ti,t0[j]):np.searchsorted(ti,t1[j])].max()-u[j])*100+(cx if xm else cx/2)>=40: g=-40+(co if s==s_ else 0)
            rows.append((d,p,s,n,g,co,u[j],xm,co))
# S
dS=[d for d in C if d.weekday() in(1,2,3)]; hh=np.arange(5,16)
for p in PR:
    V=np.stack([last(p,ts(dS,'LDN',int(h)*60)) for h in hh],1); D=DY[p]; tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1); at=tr.rolling(14).mean().shift(1).reindex(dS).ffill().values; m=(V[:,3:]-V[:,:-3])/at[:,None]; hit=np.abs(m)>=.9; ii=np.where(hit.any(1))[0]; k=hit[ii].argmax(1); ds=[dS[i] for i in ii]
    t0=ts(ds,'LDN',(8+k)*60); t1=np.minimum(t0+6*3600,ts(ds,'NY',900)); u=last(p,t0); v=last(p,t1); ok=np.abs(TI[p][np.searchsorted(TI[p],t0-60,side='right')-1]-t0)<1800; cost_tab.append(('S',p,'平均',round(avS[p],2),round(avS[p],2)))
    for j,i in enumerate(ii):
        if not ok[j]: miss['S']+=1; continue
        s=1 if m[i,k[j]]>0 else -1; R['S'].add((ds[j],p,b_ if s>0 else s_)); rows.append((ds[j],p,b_ if s>0 else s_,'S',s*(v[j]-u[j])*mult(p),avS[p],u[j],True,avS[p]))
S=pd.DataFrame(rows,columns='date pair dir s gross cost entry xm cost_pt'.split())
# yen per 1,000,000 fixed balance, author's lot formula (no rounding, no compounding)
LV={**{k:10 for k in('G1','G2','G3','G4','G5')},**{k:5 for k in('A','A2','A3','A4','B','E','G6','O','F')},**{k:2.5 for k in('J','K1','K2','L')},'N':1,'N2':1}; FX_=dict(C=.1,D=.1,H=.1,S=.2)
cl_=lambda p,d:(lambda c,k:c.values[max(np.searchsorted(k,d)-1,0)])(DY[p].c,KK[p]); KK={p:np.array(DY[p].index) for p in DY}
def yen(r):
    if r.pair==NQ: return .82e6/1e4
    u=cl_(UJ,r.date); cv=1000 if r.pair.endswith('JPY') else 10*u/cl_(CH,r.date) if r.pair==CH else 10*u*cl_(G,r.date) if r.pair==EG else 10*u*cl_(Au,r.date) if r.pair==EA else 10*u
    if r.s in FX_: return FX_[r.s]*cv
    lv=2.5 if (r.s=='F' and r.pair==Au) else LV[r.s]; base=u*(1 if r.pair[:3]=='USD' else cl_({'EUR':E,'GBP':G,'AUD':Au}[r.pair[:3]],r.date)); return lv*1e6/1e5/base*cv
S['ypp']=[yen(r) for r in S.itertuples()]; S['net']=S.gross-S.cost; S['pl']=S.net*S.ypp; S.to_pickle('long_tr.pkl' if QUIRK else 'long_noq.pkl')
pickle.dump((dict(R),cost_tab),open('long_R.pkl' if QUIRK else 'long_Rn.pkl','wb'))
print('件数',len(S),'価格なしで落とした数',dict(miss)); print(pd.DataFrame(cost_tab,columns='n p tz 入り 出'.split()).to_string())
