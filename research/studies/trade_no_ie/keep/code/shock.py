from c3 import *
I=A[(A.r>.18)&(A.r<.212)&A.pair.ne('NASDAQ100')&A.pips.notna()&(A.date<=dt.date(2026,12,10))]
off=np.arange(-240,1980,60); n=0;res=[]
for r in I.itertuples():
    sg=1 if r.dir=='buy' else -1; v=px(r.pair,[r.date],'JST',np.arange(-300,2400,30))[0]; g=lambda m:v[int((m+300)//30)]
    c=[]
    ny0=int(((pd.Timestamp(r.date)+pd.Timedelta(hours=15)).tz_localize(TZ['NY']).tz_convert(TZ['JST']).tz_localize(None)-pd.Timestamp(r.date)).total_seconds()/60)  # server22:00
    for e in range(420,1680,30):
        for nm,x in(('6h',e+360),('sv22',ny0)):
            if x<=e or x>2300: continue
            q=sg*(g(x)-g(e))-r.pips
            if .3<q<4.5: c.append((round(abs(sg*(g(e)-g(e-60))) ,0),fm(e),nm,round(q,1),round(sg*(g(e)-g(e-60)),0),round(sg*(g(e)-g(e-240)),0)))
    c.sort(reverse=True); print(S_(r.date),r.pair,r.dir,round(r.pips,1),'top by prior-1h move [abs1h,entry,exit,cost,signed1h,signed4h]',c[:3])
