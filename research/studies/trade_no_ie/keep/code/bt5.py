import pandas as pd,numpy as np,datetime as dt,holidays,glob,warnings; warnings.simplefilter('ignore')
from multiprocessing import Pool
P=dict(USDCHF=1e4,GBPUSD=1e4,AUDUSD=1e4,EURUSD=1e4,USDJPY=100,EURJPY=100,GBPJPY=100,EURGBP=1e4,EURAUD=1e4,NAS100USD=1)
def load(p):
    a=[pd.read_parquet(f,columns=['time','open','close']) for f in sorted(glob.glob(f'oa5/{p}_*'))]; b=[pd.read_parquet(f,columns=['time','open','close']) for f in sorted(glob.glob(f'oa/{p}_202[56]*'))]
    d=pd.concat(a+b).drop_duplicates('time').sort_values('time'); return p,(d.time.values.astype('int64'),d.open.values.astype(float),d.close.values.astype(float))
Y=range(2011,2028)
JP=set(holidays.JP(years=Y))|{dt.date(y,1,k) for y in Y for k in(1,2,3)}; US=set(holidays.NYSE(years=Y))
W=[d.date() for d in pd.bdate_range('2011-06-01','2026-12-31') if (d.month,d.day) not in((1,1),(12,25))]; ix={d:i for i,d in enumerate(W)}; C=[d for d in W if dt.date(2012,1,2)<=d<=dt.date(2026,12,10)]
mon={}
for d in W: mon.setdefault((d.year,d.month),[]).append(d)
T=lambda k:{v[k] for v in mon.values() if len(v)>5}
M=dict(map(load,P))
def px(p,days,tz,m,tolmin=90):
    t=pd.DatetimeIndex([pd.Timestamp(d)+pd.Timedelta(minutes=m) for d in days]).tz_localize(tz,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC').tz_localize(None).values.astype('datetime64[s]').astype('int64')
    T_,o,c=M[p]; i=np.searchsorted(T_,t); i=np.minimum(i,len(T_)-1); return np.where(np.abs(T_[i]-t)<=tolmin*60,o[i],np.nan)
NYT,LD,JS='America/New_York','Europe/London','Asia/Tokyo'
D={p:pd.Series(px(p,W,NYT,16*60 if p=='NAS100USD' else 17*60-5),W).ffill() for p in P}
def run(n,p,sg,days,tz,a,b,cost):
    days=[d for d in C if d in days]; sg=np.array([sg(d) if callable(sg) else sg for d in days],float)
    x=sg*(px(p,days,tz,b)-px(p,days,tz,a))*P[p]-cost; s=pd.Series(x,pd.to_datetime(days)).dropna()
    allx=pd.Series((px(p,C,tz,b)-px(p,C,tz,a))*P[p]*(np.sign(np.nanmean(sg)) or 1)-cost).dropna()
    o=[]
    for l,h in(('2012','2017'),('2018','2024'),('2025','2026')): z=s[l:h]; o.append(f'{len(z):4d} {z.mean():+6.2f}' if len(z) else '   0       ')
    z=s[:'2024']; print(f'{n:26s} 12-17:{o[0]} | 18-24:{o[1]} | 25-26:{o[2]} | 12-24 t={z.mean()/z.std()*len(z)**.5:+.1f} win{(z>0).mean()*100:.0f}% 同時刻全日{allx.mean():+.2f}')
nas=D['NAS100USD']; nr=(nas.pct_change()*100).shift(1); z20=((nas-nas.rolling(20).mean())/nas.rolling(20).std()).shift(1)
pm={}
for k,v in mon.items():
    i=ix[v[0]]; 
    if i>0: pm[v[-1]]=nas[W[ix[v[-1]]-1]]/nas[W[i-1]]-1
mt=lambda d:pm.get(d,0)
c={'USDCHF':2.2,'GBPUSD':2.2,'AUDUSD':2.0,'EURUSD':2.0,'USDJPY':2.1,'EURJPY':3.1,'GBPJPY':3.4,'EURGBP':1.6}
if __name__=='__main__':
    L=T(-1)-{d for d in T(-1) if d.month==12 and False}
    run('E フラン売 T-2(金以外)','USDCHF',-1,{d for d in T(-2) if d.weekday()!=4},JS,1320,2040,c['USDCHF'])
    for p,s in(('GBPUSD',1),('AUDUSD',1),('USDCHF',-1)): run('D '+p,p,lambda d,s=s:s*(1 if mt(d)>0 else -1),T(-1),LD,600,960,c[p])
    for p,s in(('GBPUSD',1),('AUDUSD',1),('USDCHF',-1),('EURGBP',-1)): run('N2 '+p,p,s,{d for d in T(-1) if mt(d)>0},LD,840,960,c[p])
    for p in('EURUSD','GBPUSD','AUDUSD'):
        run('F T-3 '+p,p,-1,T(-3),LD,900,960,c[p]); run('F NAS z20<=-1.5 '+p,p,-1,{d for d in C if z20.get(d,0)<=-1.5}-T(-3),LD,900,960,c[p])
    run('J ポンド売 前日<=-0.4%','GBPUSD',-1,{d for d,v in (D['GBPUSD'].pct_change()*100).shift(1).items() if v<=-.4},NYT,0,180,c['GBPUSD'])
    run('K1 ユロ円買 GJ3日<=-1%月木','EURJPY',1,{d for d,v in (D['GBPJPY'].pct_change(3)*100).shift(1).items() if v<=-1 and d.weekday()<4},NYT,660,1380,c['EURJPY'])
    run('G6 豪ドル買 米祝日','AUDUSD',1,US,JS,480,780,c['AUDUSD'])
    for p,s,cc in(('USDJPY',1,2.1),('USDCHF',1,2.4),('NAS100USD',1,2.)):
        run('H 買 '+p,p,1,{d for d in C if nr.get(d,0)<=-2.1},JS,480,1740,cc); run('H 売 '+p,p,-1,{d for d in C if nr.get(d,0)>=2.1},JS,480,1740,cc)
    run('G5 買 前日NAS<=-2','USDJPY',1,{d for d in C if nr.get(d,0)<=-2},JS,510,750,2.1); run('G5 売 前日NAS>=2','USDJPY',-1,{d for d in C if nr.get(d,0)>=2},JS,510,750,2.1)
    lw={max(d for d in v if d.weekday()==2) for v in mon.values() if len(v)>5}
    run('L ポンド円買 25日~&NAS z>=1.4','GBPJPY',1,{d for d in C if d.day>=25 and z20.get(d,0)>=1.4},JS,1020,1500,3.4)
