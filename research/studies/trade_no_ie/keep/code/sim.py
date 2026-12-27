import io,contextlib
src=open('score24.py').read().split("mkt=set(")[0]
with contextlib.redirect_stdout(io.StringIO()):
    exec(src); import cl,jk2; from rest import sig,SG
    from s1 import px as PXF,cap,days as Dd
Cs=[d for d in C if d<=L1]; hol=set(USH)
q=cl.cser('NASDAQ100','America/New_York',16); q=q[[x.date() not in hol or x.date()==dt.date(2025,1,9) for x in q.index]]; kk=np.array([x.date() for x in q.index]); lag=lambda s:{x:s.values[np.searchsorted(kk,x)-1] for x in Cs}
lo=lag(q<=q.rolling(20).min()); hi=lag(q>=q.rolling(20).max()); m5=lag(q.pct_change(5)*100); sJ=jk2.vJ; sK=sig('NY16',SG['EUR'],3,60,1); sK1=jk2.vK; sF=jk2.v9
old={k:len(v) for k,v in R_.items()}
for n in('F','N','L','J','K1','K2'): R_[n].clear()
for d in C:
    if d>Lc: continue
    ye=d.month==12 and d.day>=15; m=d<=L1
    if m and lo[d]==True: add('F',d,(Au,s_))
    if d in T(-3) or ye: add('F',d,(E,s_),(G,s_))
    elif m and lo[d]==True: add('F',d,(E,s_),(G,s_),(Au,s_))
    if m and d.weekday() in(3,4) and sF[d]>=1.75: add('O',d,(E,s_))
    if m:
        if m5[d]<=-5.1: add('N',d,(G,s_),(Au,s_))
        if d.day>=25 and hi[d]==True: add('L',d,('GBP/JPY',b_))
        if sJ[d]<=-.9: add('J',d,(G,s_))
        if d.weekday()<4 and sK1[d]>=1.43: add('K1',d,(EJ,b_))
        if sK[d]>=1.0: add('K2',d,(EJ,s_))
pickle.dump({k:v for k,v in R_.items()},open('w25/R_new.pkl','wb'))
import sfin
gb5=gb((5,10,15,20,25)); R_['G5']={x for x in R_['G5'] if not(x[2]=='buy' and x[0] in gb5)}|{(d,UJ,s_) for d in Cs if (zq.get(d,0) if d<=L1 else 0)>=1.45 and d not in bank|us}
R_['S']={k for k in sfin.BEST if k[0]<=L1}
# 12/25 is not shifted to 12/24; A4 = A3's 5-weekday-fall rule on non-gotobi days from 12/16
import calendar
for n in('A','B'): R_[n]={x for x in R_[n] if (x[0].month,x[0].day)!=(12,24)}
_u=DY['USD/JPY'].c; _w=[x.date() for x in pd.bdate_range('2025-11-20','2025-12-31')]; _v=_u.reindex(_w).ffill()
if 'A4' not in R_: R_['A4']=set()
R_['A4']|={(d,UJ,b_) for i,d in enumerate(_w) if d>=dt.date(2025,12,16) and d not in (gb((5,10,15,20,25))|{dt.date(2025,12,30)}) and d!=dt.date(2025,12,25) and _v.iloc[i-1]<_v.iloc[i-6]}
# 2026/12 closes read from the video's own chart (JST dates)
_c={dt.date(2026,12,k):v for k,v in {7:160.36,8:160.75,9:161.08,10:161.64,11:161.38,14:161.84,15:161.76,16:162.17,17:161.52,18:161.84,21:161.61,22:161.66,23:161.80}.items()}; _k=sorted(_c)
_n=_k[7:]+[dt.date(2026,12,24)]; _k=_k+[dt.date(2026,12,24)]
A4_26=[d for d in _n if d.day!=18 and _c[_k[_k.index(d)-1]]<_c[_k[_k.index(d)-6]]]; print('A4 2025',sorted(str(x[0]) for x in R_['A4']),'2026',list(map(str,A4_26)))
R_['A4']|={(d,UJ,b_) for d in A4_26}
A.loc[(A.date==dt.date(2026,12,24))&(A.pair==UJ)&(A.dir=='buy'),'strategy']='A4'
A['k']=list(zip(A.date,A.pair,A.dir)); tot=[0,0,0]
for n in sorted(set(A.strategy)):
    a={x for x in A[(A.strategy==n)&(A.date<=L1)].k}; f={x for x in R_[n] if x[0]<=L1}; tot[0]+=len(a&f); tot[1]+=len(f); tot[2]+=len(a); print(n,f'的中{len(a&f)} 発火{len(f)} 実際{len(a)}',end=' | ')
print('\n合計 的中/発火/実際',tot)
# simulate
SPT=dict(A4=('JST',570,595),A=('JST',-55,590),A2=('LDN',540,1260),A3=('JST',570,595),B=('JST',595,900),C=('NY',60,420),D=('LDN',600,960),E=('JST',1320,2040),F=('LDN',900,960),O=('JST',1020,1260),G1=('JST',480,660),G2=('JST',1080,1320),G3=('JST',600,720),G4=('JST',1110,1260),G5=('JST',510,750),G6=('JST',480,780),H=('JST',480,1740),J=('NY',0,180),K1=('NY',660,1380),K2=('NY',60,420),L=('LDN',540,1020),N=('LDN',900,960),N2=('LDN',840,960))
lots=pickle.load(open('w25/lots.pkl','rb')); sp={UJ:2.2,E:1.6,G:2.4,Au:2.2,CH:2.1,EJ:2.8,'GBP/JPY':3.6,EG:1.6,'EUR/AUD':2.8,'NASDAQ100':2}; cl_={p:DY[p].c for p in DY}
def conv(p,d):
    g=lambda x:float(cl_[x].get(d,np.nan)); u=g(UJ)
    return 1000 if p.endswith('JPY') else u if p=='NASDAQ100' else 10*u/g(CH) if p==CH else 10*u*g(G) if p==EG else 10*u*g(Au) if p=='EUR/AUD' else 10*u
rows=[]
for n,(tz,a,b) in SPT.items():
    for p in {x[1] for x in R_[n]}:
        ev=sorted(x for x in R_[n] if x[1]==p and x[0]<=Lc); ds=[x[0] for x in ev]; of=np.array([a,430 if n=='A' else a,b,1860 if p=='NASDAQ100' else b]); V=PXF(p,ds,tz,of)
        if tz!='NY':
            q_=np.array([dt.date(2025,3,10)<=d<=dt.date(2025,3,28) or dt.date(2026,3,9)<=d<=dt.date(2026,3,27) for d in ds])
            if q_.any(): V[q_]=PXF(p,ds,tz,of+60)[q_]
        for x,v in zip(ev,V):
            en=v[1] if n=='A' and x[0].weekday()==0 else v[0]; s=1 if x[2]=='buy' else -1; ref=None if n in('C','D','H','S') else {UJ:157.8,EJ:185.8}.get(p); z=s*(v[3]-en)*((en/100/ref) if ref else 1)-sp[p]
            if n=='B' and not np.isnan(z): z=max(z,-42.2)
            rows.append((x[0],p,x[2],n,z,conv(p,x[0])))
# S
with contextlib.redirect_stdout(io.StringIO()): import sm
for k in sorted(R_['S']): rows.append((k[0],k[1],k[2],'S',sfin.trade(k,sfin.BEST[k][0])-sp[k[1]],conv(k[1],k[0])))
S_=pd.DataFrame(rows,columns='date pair dir s z cv'.split()); S_.loc[S_.pair=='NASDAQ100','z']=0; bad=S_.z.isna().sum(); S_=S_.dropna()
from lev import base
LV=collections.defaultdict(lambda:5,{k:min((1,1.25,2.5,5,10),key=lambda z:abs(z-v)) for k,v in pickle.load(open('w25/lev.pkl','rb')).items()}); FX_=dict(C=.1,D=.1,H=.1,S=.2)
import hq
bal=1e6; tr=[]
for d,g in S_.sort_values('date').groupby('date'):
    pl=0
    for r in g.itertuples():
        l=np.floor(bal*.2/1e6*10+1e-9)/10 if r.pair=='NASDAQ100' else np.floor(FX_[r.s]*bal/1e6*100+1e-9)/100 if r.s in FX_ else np.floor(LV[r.s,r.pair]*bal/1e5/base(r.pair,d)*100+1e-9)/100; x=(.82*hq.ret(d,1 if r.dir=='buy' else -1)-.00008)*bal if r.pair=='NASDAQ100' else l*r.z*r.cv; pl+=x; tr.append((d,r.pair,r.dir,r.s,l,x))
    bal+=pl
X=pd.DataFrame(tr,columns='date pair dir s lot pl'.split()); X.to_csv('w25/sim.csv',index=False)
print('価格なし',bad,'再現 件数',len(X),'実際',len(A)); Xy=X.groupby([d.year for d in X.date]).pl.agg(['size','sum']); Ay=A.groupby('yr').pl.agg(['size','sum']); print(Xy.round(0),Ay.round(0),'最終残高 再現',round(bal),'実際',round(1e6+A.pl.sum()))
m1=X.groupby([d.strftime('%y%m') for d in X.date]).pl.sum()/1e4; m2=A.groupby([d.strftime('%y%m') for d in A.date]).pl.sum()/1e4; print(pd.DataFrame({'再現':m1,'実際':m2}).round(1).T.to_string()); print('月次相関',round(np.corrcoef(m1,m2)[0,1],3))
print(pd.DataFrame({'再現':X.groupby('s').pl.sum()/1e4,'実際':A.groupby('strategy').pl.sum()/1e4}).round(1).T.to_string())

Z=X.merge(A.assign(k2=1)[['date','pair','dir','strategy','lot','pl']].rename(columns={'strategy':'s','lot':'実ロット','pl':'実損益'}),on=['date','pair','dir','s'],how='outer',indicator=True); print(Z._merge.value_counts().to_dict()); h=Z[Z._merge=='both']; print('損益の相関',round(h[['pl','実損益']].corr().iloc[0,1],3),'同じ取引どうしの損益合計(万)',round(h.pl.sum()/1e4,1),round(h['実損益'].sum()/1e4,1)); print('勝ち負けの一致',round((np.sign(h.pl)==np.sign(h['実損益'])).mean(),3))
Z['状態']=Z._merge.map({'both':'一致','left_only':'ルールだけ(実際は取引なし)','right_only':'実際だけ(ルールで出ない・価格なし)'}).astype(str); Z=Z.drop(columns='_merge').rename(columns={'date':'日付','pair':'ペア','dir':'売買','s':'記号','lot':'再現ロット','pl':'再現損益'}); Z['再現損益']=Z['再現損益'].round(); Z['再現ロット']=Z['再現ロット'].round(2); Z.sort_values(['日付','記号']).to_csv('/home/user/fx_trade_analysis/reproduction_vs_actual.csv',index=False,encoding='utf-8-sig')
