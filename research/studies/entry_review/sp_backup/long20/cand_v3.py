"""Trigger v3 (12/24 user): the entry is the close beyond a proper M15 counter swing (buy: the 戻り高値, which is also the neck of an M15 double bottom).
A correction TL break alone is NOT an entry (too many fakes). A proper swing = after it, price went at least PROM*ATR4 the other way (shallow 5-minute
level highs are not highs). One candidate per pullback, as v2. argv: PROM (default 0.3)."""
import sys,collections
PROM=float(sys.argv[1]) if len(sys.argv)>1 else 0.3
sys.argv=['x','rm','1.0']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0])
def trig(v,t0,tmax,lv,a4):
    i0,i1=MJ.searchsorted(t0,'right'),MJ.searchsorted(tmax,'right'); c=Mc*v; lo=(Ml if v>0 else -Mh)
    for i in range(i0,i1):
        t=int(MJ[i])
        if v*((Ml if v>0 else Mh)[i]-lv)<-1.0*a4: return (t,'失敗')
        P=[r for r in PM[:PMK.searchsorted(t,'right')] if r[1]==v and r[2]>=t0-12*60]
        for r in P[::-1]:
            k=MJ.searchsorted(r[2]+15)                     # bars after the swing
            if k>=i: continue
            dip=v*r[3]-(lo[k:i].min() if v>0 else lo[k:i].min())
            if dip<PROM*a4: continue                       # shallow: not a high
            if c[i]>v*r[3] and c[i-1]<=v*r[3]: return (t,'M15 戻り高値抜け')
            break
    return None
yrs=sum((b-a)/525600 for _,a,b in WIN)
M=[o for o in O if o['type'] in('pb','ps')]
for src,vf in (('あなたの目線',lambda n,t:uview(t)),('目線 v1',lambda n,t:at(V1[n],t))):
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    got=[]
    for o in M:
        s=1 if o['type']=='pb' else -1
        m=[e for e in ent if e['v']==s and e['t0']-4*60<=o['t1']<=e['te']+8*60]
        if m: e=min(m,key=lambda e:abs(e['te']-o['t1'])); got.append((o,(e['te']-15-o['t1'])/60))
    g=np.array([x[1] for x in got])
    print(f"{src}: 候補 {len(ent)/yrs:.0f}/年、印 {len(M)} のうち拾えた {len(got)}、時間差（候補−印）中央値 {np.median(g):+.2f} 時間、±30 分以内 {(np.abs(g)<=0.5).sum()}、±1 時間以内 {(np.abs(g)<=1).sum()}")
    if src=='あなたの目線':
        MOV={'03-09-09','03-09-17','03-09-19','03-09-29','03-10-22','03-12-02','03-12-05'}
        print('  動かしてもらった印:',[(f(o['t1']),round(d,2)) for o,d in got if f(o['t1'])[:8] in MOV])
