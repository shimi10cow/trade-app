import sys,os,json,datetime
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
exec(open('long20/hz2.py').read())
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
O=json.load(open('db10/all.json'))['objs']; Bx=[o for o in O if o['type']=='b' and not o.get('no')]
import calendar
for s,ts in ((1,'2003-09-29 22:00'),(1,'2003-12-02 23:15'),(-1,'2004-03-02 10:45'),(-1,'2010-02-17 20:15'),(1,'2018-03-23 11:30')):
    t=int(calendar.timegm(datetime.datetime.strptime(ts,'%Y-%m-%d %H:%M').timetuple())//60)
    i=MJ.searchsorted(t,'right')-1; x=(Ml if s>0 else Mh)[i-8:i+1]; x=x.min() if s>0 else x.max(); A=A4[HJ.searchsorted(t,'right')-1]
    old=[(k,round(p,4),round(abs(x-p)/A,1)) for p,k in hz_old(s,t) if abs(x-p)<=0.5*A]
    new=[(k,round(p,4),round(abs(x-p)/A,1)) for p,k in hz_new(s,t)]
    bx=[(o['tf'],f(min(o['t1'],o['t2'])),round(min(o['p1'],o['p2']),4),round(max(o['p1'],o['p2']),4)) for o in Bx if min(o['t1'],o['t2'])-3*1440<=t<=max(o['t1'],o['t2'])+3*1440 and min(o['p1'],o['p2'])-1*A<=x<=max(o['p1'],o['p2'])+1*A]
    # which old level: the pivot
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    src=[(('高値' if r[1]>0 else '安値'),f(r[2]),round(r[3],4)) for r in P if any(abs(r[3]-p)<1e-9 for _,p,_ in old)]
    print(ts,'買' if s>0 else '売','押しの極値',round(x,4),'\n  今の線（近い物）',old,src,'\n  直した線',new,'\n  あなたの箱',bx)
