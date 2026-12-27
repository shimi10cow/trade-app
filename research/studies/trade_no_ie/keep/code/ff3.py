import pandas as pd,numpy as np,datetime as dt,sys
sys.path.insert(0,'.')
h=pd.read_pickle('ffh.pkl'); NY='America/New_York'; LD='Europe/London'; CE='Europe/Berlin'
g=lambda k,ns:h[(h.Currency==k)&h.Event.isin(ns)]
R={}
P={}
for p in('EURUSD','GBPUSD','USDJPY'):
    d=pd.read_parquet(f'lx/{p}.parquet').tz_convert('UTC') if False else pd.read_parquet(f'lx/{p}.parquet'); r=(d.high.resample('15min').max()-d.low.resample('15min').min())/d.close.resample('15min').last()*1e4; P[p]=r
def spike(p,t): # range of the 15-min bar at t relative to the median of same clock time in the +-20 days
    r=P[p]; t=pd.Timestamp(t); a=r.get(t,np.nan); m=np.nanmedian([r.get(t+pd.Timedelta(days=k),np.nan) for k in range(-20,21) if k]); return a/m
def build(n,x,tz,off,p,wd):
    out={}
    for t in x.t:
        l=t.tz_convert(tz); c=[]
        for k in(0,1):
            d=(l+pd.Timedelta(days=k)).date()
            if d.weekday()>4: continue
            hm=off(d); z=pd.Timestamp(d.year,d.month,d.day,*hm,tz=tz).tz_convert('UTC'); c.append((d,z,spike(p,z)))
        if not c: continue
        w=[q for q in c if q[0].weekday()==wd]; b=w[0] if w else max(c,key=lambda q:q[2] if q[2]==q[2] else 0); out[b[0]]=(b[1],b[2])
    # drop neighbours within 3 days: keep larger spike
    ks=sorted(out); keep=[]
    for d in ks:
        if keep and (d-keep[-1]).days<=3:
            if out[d][1]>out[keep[-1]][1]: keep[-1]=d
        else: keep.append(d)
    s=pd.Series({d:out[d][1] for d in keep}); R[n]={d:out[d][0] for d in keep}; print(n,len(keep),'跳ね(中央)',round(s.median(),1),'1.5倍未満',(s<1.5).sum(),[str(d) for d in s[s<1.5].index][:8],{y:sum(d.year==y for d in keep) for y in range(2011,2026)})
fom=lambda d:(14,0) if d.year>=2013 else ((12,30) if d in{dt.date(2011,4,27),dt.date(2011,6,22),dt.date(2011,11,2),dt.date(2012,1,25),dt.date(2012,4,25),dt.date(2012,6,20),dt.date(2012,9,13),dt.date(2012,12,12)} else (14,15))
build('米雇用統計',g('USD',['Non-Farm Employment Change']),NY,lambda d:(8,30),'EURUSD',4)
build('米CPI',g('USD',['CPI m/m','Core CPI m/m','CPI y/y']),NY,lambda d:(8,30),'EURUSD',9)
F='2011-01-26 2011-03-15 2011-04-27 2011-06-22 2011-08-09 2011-09-21 2011-11-02 2011-12-13 2012-01-25 2012-03-13 2012-04-25 2012-06-20 2012-08-01 2012-09-13 2012-10-24 2012-12-12 2013-01-30 2013-03-20 2013-05-01 2013-06-19 2013-07-31 2013-09-18 2013-10-30 2013-12-18 2014-01-29 2014-03-19 2014-04-30 2014-06-18 2014-07-30 2014-09-17 2014-10-29 2014-12-17 2015-01-28 2015-03-18 2015-04-29 2015-06-17 2015-07-29 2015-09-17 2015-10-28 2015-12-16 2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14 2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13 2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19 2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11 2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16 2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15 2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14 2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13 2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18 2025-01-29 2025-03-19'.split()
f={}
for s in F: d=dt.date.fromisoformat(s); f[d]=pd.Timestamp(d.year,d.month,d.day,*fom(d),tz=NY).tz_convert('UTC')
s=pd.Series({d:spike('EURUSD',z) for d,z in f.items()}); R['FOMC']=f; ff={t.tz_convert(NY).date() for t in g('USD',['FOMC Statement','Federal Funds Rate']).t}; print('FOMC',len(f),'跳ね(中央)',round(s.median(),1),'1.5倍未満',[str(d) for d in s[s<1.5].index],'一覧に当日か前日の記録あり',sum(d in ff or d-dt.timedelta(1) in ff for d in f))
build('欧州中銀',g('EUR',['Main Refinancing Rate','Minimum Bid Rate','ECB Press Conference']),CE,lambda d:(14,15) if d>=dt.date(2022,7,1) else (13,45),'EURUSD',3)
build('英中銀',g('GBP',['Official Bank Rate','MPC Official Bank Rate Votes']),LD,lambda d:(12,0),'GBPUSD',3)
import pickle; pickle.dump(R,open('evt.pkl','wb'))
j=h[(h.Currency=='JPY')&h.Event.isin(['BOJ Policy Rate','Monetary Policy Statement','BOJ Press Conference','Overnight Call Rate'])].t.dt.tz_convert('Asia/Tokyo'); print([str(x)[:16] for x in j.iloc[:6]],[str(x)[:16] for x in j.iloc[-8:]])
