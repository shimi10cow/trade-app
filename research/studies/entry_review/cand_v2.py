"""Entry candidates v2 (one pullback per H4 level per H4 leg: a level is used once until a new H4 high/low in the view direction): one per pullback. A pullback starts when price touches an H4 level (fort / broken previous high / propulsion TL,
+-0.3 ATR4) in the view direction. The entry is the FIRST of three M15 triggers after the touch: (T1) M15 Dow turn, (T2) M15 double bottom
(two M15 lows within 0.3 ATR4, close beyond the neck between them), (T3) M15 correction TL break (line through the last two M15 counter swings).
The pullback ends at the trigger, when price goes 1 ATR4 through the level, or after 2 days. A user mark matches if it lies in the pullback
(touch - 4h .. trigger + 8h); the time and price gap are recorded separately. No R."""
import collections
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v1.py').read().split("for src in")[0])
import sys
PREV=sys.argv[1] if len(sys.argv)>1 else 'all'; EXT=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
SH=DW['H1']['st']
def h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return SH[k][1]
_lv=levels
def levels(v,t):
    L=_lv(v,t)
    if PREV=='all': return L
    pre=[x for x in L if x[1]=='前の高値']; oth=[x for x in L if x[1]!='前の高値']
    if PREV=='rm':                       # return move only (12/23 comments): clearly broken, price then went >=EXT ATR4 beyond, and now the H1 Dow is against the view (a real correction)
        j=HJ.searchsorted(t,'right')-1; ok=[]
        for p,k in pre:
            r=[q for q in P4[:PK['H4'].searchsorted(t,'right')] if q[1]==v and abs(q[3]-p)<1e-9][-1]
            k0=HJ.searchsorted(r[4]); bx=np.nonzero(v*(Hc[k0:j+1]-p)>0)[0]
            if not len(bx): continue
            kb=k0+bx[0]; far=(Hh[kb:j+1].max()-p) if v>0 else (p-Hl[kb:j+1].min())
            if far>=EXT*A4[j] and h1tr(t)==-v: ok.append((p,k))
        pre=ok[-1:]
        return oth+pre
    if not pre: return oth
    # only the most recently broken previous high (the one closest to price on the view side)
    j=HJ.searchsorted(t,'right')-1; c=Hc[j]; best=min(pre,key=lambda x:v*(c-x[0]) if v*(c-x[0])>=-0.3*A4[j] else 9e9)
    return oth+[best]
PM=DW['M15']['piv']; PMK=PK['M15']
def mpiv(t,since): return [r for r in PM[:PMK.searchsorted(t,'right')] if r[2]>=since]
def trig(v,t0,tmax,lv,a4):
    """first trigger after t0; returns (t, kind) or (t,'失敗') / None"""
    i0,i1=MJ.searchsorted(t0,'right'),MJ.searchsorted(tmax,'right')
    mt=[t for t,vv in MT if vv==v and t0<t<=tmax]; t1=mt[0] if mt else None
    for i in range(i0,i1):
        t=int(MJ[i])
        if t1 is not None and t>=t1: return (t1,'M15 ダウ転換')
        if v*((Ml if v>0 else Mh)[i]-lv)<-1.0*a4: return (t,'失敗')
        P=mpiv(t,t0-4*60)
        lows=[r for r in P if r[1]==-v]; highs=[r for r in P if r[1]==v]
        if len(lows)>=2 and abs(lows[-1][3]-lows[-2][3])<=0.3*a4:
            nk=[h for h in highs if lows[-2][2]<h[2]<lows[-1][2]]
            if nk and v*(Mc[i]-max(h[3]*v for h in nk)*v)>0 and v*(Mc[i-1]-max(h[3]*v for h in nk)*v)<=0: return (t,'M15 ダブル')
        cs=[h for h in highs if h[2]>=t0-4*60]
        if len(cs)>=2 and v*(cs[-1][3]-cs[-2][3])<0:
            sl=(cs[-1][3]-cs[-2][3])/(cs[-1][2]-cs[-2][2]); L=cs[-1][3]+sl*(t-15-cs[-1][2])
            if v*(Mc[i]-L)>0 and v*(Mc[i-1]-(L-sl*15))<=0: return (t,'M15 調整TL')
    return None
USED=set()
def episodes(viewf,name,a,b):
    E=[]; v_end={1:-1e9,-1:-1e9}
    for i in range(MJ.searchsorted(a),MJ.searchsorted(b)):
        t=int(MJ[i])
        if i%4: continue                      # check touches once an hour
        for v in (1,-1):
            if t<v_end[v] or viewf(name,t)!=v: continue
            a4=A4[HJ.searchsorted(t,'right')-1]; x=(Ml if v>0 else Mh)[i-3:i+1]; x=x.min() if v>0 else x.max()
            hit=[(p,k) for p,k in levels(v,t) if -0.3*a4<=v*(x-p)<=0.3*a4]
            if not hit: continue
            hp=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==v]; leg=hp[-1][0] if hp else -1
            hit=[(p,k) for p,k in hit if (v,leg,k,round(p/(0.3*a4))) not in USED]
            if not hit: continue
            lv,k=hit[0]
            for p,kk in hit: USED.add((v,leg,kk,round(p/(0.3*a4))))
            r=trig(v,t,t+2*1440,lv,a4)
            te=r[0] if r else t+2*1440
            E.append(dict(v=v,t0=t,te=te,trig=(r[1] if r else '時間切れ'),line='・'.join(sorted(set(k for _,k in hit))),a4=a4))
            v_end[v]=te+60
    return E
VF={'あなたの目線':lambda n,t:uview(t),'目線 v1':lambda n,t:at(V1[n],t),'H4 ダウだけ':lambda n,t:h4tr(t)}
yrs=sum((b-a)/525600 for _,a,b in WIN); ALL={}
for src,vf in VF.items():
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(vf,name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    got=[];gap=[]
    for o in M:
        s=1 if o['type']=='pb' else -1
        m=[e for e in ent if e['v']==s and e['t0']-4*60<=o['t1']<=e['te']+8*60]
        if m:
            e=min(m,key=lambda e:abs(e['te']-o['t1'])); got.append((o,e))
            j0,j1=MJ.searchsorted(o['t1'],'right')-1,MJ.searchsorted(e['te'],'right')-1
            gap.append(((e['te']-o['t1'])/60, s*(Mc[j1]-Mc[j0])/e['a4']))
    g=np.array(gap) if gap else np.zeros((0,2))
    print(f"{src}: 押し {len(E)}、そのうち入った {len(ent)}（{len(ent)/yrs:.0f}/年）、印 {len(M)} のうち拾えた {len(got)}、"
          f"ずれ 中央値 {np.median(g[:,0]) if len(g) else 0:+.1f} 時間・{np.median(g[:,1]) if len(g) else 0:+.2f} ATR4（＋は候補が遅い・不利）")
    print('   きっかけ:',dict(collections.Counter(e['trig'] for e in E)))
    ALL[src]=(E,got)
E,got=ALL['あなたの目線']
print('\n(あなたの目線) 拾えた印のきっかけ:',dict(collections.Counter(e['trig'] for _,e in got)))
gl=[e['line'] for _,e in got]; print('   線:',dict(collections.Counter(gl)))
json.dump({k:[dict(e) for e in v[0]] for k,v in ALL.items()},open(f'{SP}/long20/cand_v2.json','w'),ensure_ascii=False,default=int)
