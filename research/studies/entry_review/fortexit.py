"""Stop beyond the H4 fort (protected level of the H4 Dow trend) and hold while the H4 trend lasts (trail to the newest fort)."""
import json,glob,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
M=m.resample('15min').agg(agg).dropna(); MJ=server_to_jst_min(pd.DatetimeIndex(M.index))+15; Mh,Ml,Mc=M.h.values,M.l.values,M.c.values
H=m.resample('4h').agg(agg).dropna(); HJ=server_to_jst_min(pd.DatetimeIndex(H.index))+240
tr=np.maximum(H.h-H.l,np.maximum(abs(H.h-H.c.shift()),abs(H.l-H.c.shift()))); A4=tr.rolling(14).mean().values
ST=json.load(open(f'{SP}/review/data/dow_EURUSD_H4.json'))['st']; SK=np.array([r[0] for r in ST])
def state(t): i=SK.searchsorted(t,'right')-1; return ST[i] if i>=0 else None
def run(s,t,maxd=60,buf=0.2):
    a=A4[HJ.searchsorted(t,'right')-1]; j=MJ.searchsorted(t,'right')-1; e=Mc[j]; r=state(t)
    if not r or r[1]!=s or r[2] is None: return None
    st=r[2]-s*buf*a; R=s*(e-st)
    if R<=0.2*a: return None
    out=dict(fR=round(R/a,2)); k1=MJ.searchsorted(t+maxd*1440); fixed={}
    cur=st; i=j+1; hit=None
    # step through M15 bars; update trailing stop when a newer H4 state with the same trend is known
    ks=SK.searchsorted(t,'right'); best=0
    while i<k1:
        while ks<len(ST) and ST[ks][0]<=MJ[i]:
            q=ST[ks]; ks+=1
            if q[1]==s and q[2] is not None and s*(q[2]-s*buf*a-cur)>0: cur=q[2]-s*buf*a
        adv=Ml[i] if s>0 else Mh[i]; fav=Mh[i] if s>0 else Ml[i]
        for w in (2,3):
            if w not in fixed and s*(fav-e)>=w*R: fixed[w]=1
        if s*(adv-cur)<=0:
            for w in (2,3): fixed.setdefault(w,0)
            hit=(cur-e)*s/R; break
        best=max(best,s*(fav-e)/R); i+=1
    if hit is None: hit=s*(Mc[min(i,len(Mc)-1)]-e)/R
    for w in (2,3): fixed.setdefault(w,0)
    return dict(out,f2=fixed[2],f3=fixed[3],trail=round(hit,2),days=round((MJ[min(i,len(MJ)-1)]-t)/1440,1),fmfe=round(best,1))
rows=[]
for f in sorted(glob.glob(f'{SP}/long20/f6_20*.json')):
    y=int(f[-9:-5])
    for c in json.load(open(f)):
        if c.get('R_atr') is None: continue
        o=run(c['s'],c['t'])
        if o: rows.append(dict(year=y,s=c['s'],t=c['t'],drops=c.get('drops'),wide=c.get('wide'),broken=c.get('broken'),r3=c['r3'],**o))
U=[]
for fn,yy in (('area2010.json',2010),('area2018.json',2018)):
    for c in json.load(open(f'{SP}/long20/{fn}')):
        if c['grp'] in('▲▼','候補'):
            o=run(c['s'],c['t'])
            if o: U.append(dict(year=yy,grp=c['grp'],when=c['when'],s=c['s'],r3=c['r3'],**o))
json.dump(dict(auto=rows,user=U),open(f'{SP}/long20/fortexit.json','w'),default=float)
R=pd.DataFrame(rows); R['P']=np.where(R.year<2016,'前','新')
for p in ('前','新'):
    X=R[R.P==p]
    print(p,len(X),'回 損切り幅',X.fR.median(),'ATR4 | 2R',f"{(X.f2*2-(1-X.f2)).mean():+.2f}",'3R',f"{(X.f3*3-(1-X.f3)).mean():+.2f}",'| H4 が続く間持つ',f"{X.trail.mean():+.2f}R 勝ち {(X.trail>0).mean()*100:.0f}% 中央 {X.trail.median():+.2f} 日数 {X.days.median()}",
          '年プラス',sum(g.trail.mean()>0 for _,g in X.groupby('year')),'/',X.year.nunique())
    Z=X[(X.drops<15)&~X.wide.fillna('').str.contains('H4|H1')]; print('   進みすぎ・広い線を除く',len(Z),f"{Z.trail.mean():+.2f}R",'年プラス',sum(g.trail.mean()>0 for _,g in Z.groupby('year')),'/',Z.year.nunique())
Uu=pd.DataFrame(U)
for (y,g),X in Uu.groupby(['year','grp']): print(y,g,len(X),'回 2R',f"{(X.f2*2-(1-X.f2)).mean():+.2f}",'持つ',f"{X.trail.mean():+.2f}R",'損切り幅',X.fR.median())
