"""Entry moment: for each ▲▼, compare the mark bar with the other M15 bars of the same side within ±48 h (not within ±2 h).
What is present at the mark bar but rare around it?"""
import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/abc2010.py').read().split("ABC=abc_events()")[0])
import datetime; g=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
ABC=abc_events(); ABCt={s:np.array([e[0] for e in ABC[s]]) for s in (1,-1)}
M=F['M15']; MJ=M.J.values+15; Mo,Mh,Ml,Mc=M.o.values,M.h.values,M.l.values,M.c.values
H=F['H1']; HJ=H.J.values+60; Ho,Hh,Hl,Hc=H.o.values,H.h.values,H.l.values,H.c.values
ema=pd.Series(Mc).ewm(span=20).mean().values
def recent(E,t,mins): return bool(((E>t-mins)&(E<=t)).any())
def h1bar(s,t):
    i=HJ.searchsorted(t,'right')-1
    if i<1: return {}
    o,h,l,c=Ho[i],Hh[i],Hl[i],Hc[i]; rng=h-l+1e-9; body=abs(c-o)
    wick=(min(o,c)-l) if s>0 else (h-max(o,c))
    pin= wick>=0.5*rng and s*(c-o)>=0
    eng= s*(c-o)>0 and s*(c-(Ho[i-1] if s>0 else Ho[i-1]))>0 and body>abs(Hc[i-1]-Ho[i-1]) and s*(Hc[i-1]-Ho[i-1])<0
    return dict(h1_pin=pin,h1_engulf=eng,h1_dir=s*(c-o)>0)
LV=[l for l in O if l['type'] in('t','b')]
def feat(s,t):
    j=MJ.searchsorted(t,'right')-1; a=atr4(t); e=ext(s,t)
    f=dict(abc_30=recent(ABCt[s],t,30),abc_2h=recent(ABCt[s],t,120),ctl15_30=recent(CTn[s],t,30),dow15_30=recent(FL15[s],t,30),ctl1_60=recent(CT1[s],t,60),
           off_low=round(s*(Mc[j]-e)/a,2),                       # how far price already left the pullback extreme
           low_age=round((t-MJ[M.J.searchsorted(t-240,'right')+int(np.argmin(Ml[M.J.searchsorted(t-240,'right'):j+1]) if s>0 else np.argmax(Mh[M.J.searchsorted(t-240,'right'):j+1]))])/60,1),
           above_ema=s*(Mc[j]-ema[j])>0, m15_dir=s*(Mc[j]-Mo[j])>0, last4=int(sum(s*(Mc[k]-Mo[k])>0 for k in range(j-3,j+1))),
           hour=int((t//60)%24), user_line=bool(near_user(s,t)), dow_wk=int(((t//1440)+4)%7))
    f.update(h1bar(s,t)); return f
marks=[o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1]
rows=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; tf=o.get('tf') or 'H1'; te=o['t1']+TFM.get(tf,60)
    rows.append(dict(mid=o['id'],tf=tf,s=s,t=te,mark=1,**feat(s,te)))
    for t in MJ[(MJ>=te-48*60)&(MJ<=te+48*60)]:
        if abs(t-te)<=120: continue
        rows.append(dict(mid=o['id'],tf=tf,s=s,t=int(t),mark=0,**feat(s,int(t))))
json.dump(rows,open(f'{SP}/long20/moment_{sys.argv[4]}.json','w'),default=lambda x: x.item() if hasattr(x,'item') else str(x)); print(sys.argv[4],len(marks),len(rows))
