"""Try variants of the auto propulsion TL and see which reproduces the user's own propulsion lines."""
import sys,json,itertools,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_user.py').read().split('rows=[]')[0])
DW4=json.load(open(f'{SP}/review/data/dow_EURUSD_H4.json'))['st']
def trend4(t):
    k=np.searchsorted([r[0] for r in DW4],t,'right')-1; return DW4[k][1] if k>=0 else 0
def pivots(tfs,te,kind,span):
    out=[]
    for tf in tfs:
        P={}
        for r in DW[tf]['piv']:
            if r[4]>te: break
            P[r[0]]=r
        out+=[(r[2],r[3]) for r in P.values() if r[1]==kind and r[2]>=te-span]
    out=sorted(set(out)); ded=[]
    for t,p in out:                                 # same swing seen on several TFs -> keep one
        if ded and t-ded[-1][0]<=60 and abs(p-ded[-1][1])<1e-4: continue
        ded.append((t,p))
    return ded
def auto(s,te,tfs,span,gap,minsl,choose):
    X=F['H1']; j=X.J.searchsorted(te,'right')-1; A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    L=pivots(tfs,te,-s,span)
    if len(L)<2: return None
    cl=X.c.values; hi=X.h.values if s>0 else -X.l.values; J=X.J.values
    cands=[]
    for (ta,pa),(tb,pb) in itertools.combinations(L[-10:],2):
        if tb-ta<gap: continue
        sl=(pb-pa)/(tb-ta)*1440*s           # price per day, in trend direction
        if sl<minsl*A4: continue
        ia,ib=np.searchsorted(J,ta),np.searchsorted(J,tb)
        if not ((hi[ib+1:j+1]>(hi[ia:ib+1].max())).any()): continue      # made a new extreme after point 2
        line=lambda t: pa+(pb-pa)/(tb-ta)*(t-ta)
        xs=np.arange(ib+1,j+1)
        if len(xs) and ((s*cl[xs])<(s*line(J[xs])-0.3*A4)).any(): continue          # closed through: broken
        if any(s*p<s*line(t)-0.3*A4 for t,p in L if ta<t<tb): continue              # cuts through a swing between the points
        touches=sum(abs(p-line(t))<=0.3*A4 for t,p in L if t>=ta)
        cands.append(dict(ta=ta,tb=tb,line=line,touch=touches,sl=sl/A4))
    if not cands: return None
    key={'touch':lambda c:(c['touch'],c['tb']),'newest':lambda c:(c['tb'],c['touch']),'newest_steep':lambda c:(c['tb'],c['sl']),'newest_flat':lambda c:(c['tb'],-c['sl'])}[choose]
    return max(cands,key=key)
U=[]
for l in O:
    if l['type']!='t' or l.get('tf') not in('H4','H1','D1'): continue
    sd=side_of(l); slope=np.sign(l['p2']-l['p1'])*(1 if l['t2']>l['t1'] else -1)
    s=1 if (sd=='lo' and slope>0) else -1 if (sd=='hi' and slope<0) else 0
    if not s: continue
    te=l.get('rt') or max(l['t1'],l['t2'])+1440
    if trend4(te)!=s and l.get('tf')!='H1': pass
    U.append((l,s,te))
def ok(l,a,te):
    if a is None: return False
    A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    ul=lambda t: l['p1']+(l['p2']-l['p1'])/(l['t2']-l['t1'])*(t-l['t1'])
    return abs(ul(te)-a['line'](te))<=0.4*A4 and abs(ul(te-1440)-a['line'](te-1440))<=0.4*A4
VAR={'H4':[('H4',),('H4','H1')],'H1':[('H1',),('H1','M15')]}
for big in ('H4','H1'):
    S=[(l,s,te) for l,s,te in U if (l['tf'] in('H4','D1'))==(big=='H4')]
    print(f'\n## {big} の推進TL（あなたの線 {len(S)} 本）')
    for tfs in VAR[big]:
        for gap in ([2*1440,1*1440,0.5*1440] if big=='H4' else [0.5*1440,0.25*1440]):
            for minsl in (0.2,0.4):
                for ch in ('touch','newest','newest_steep','newest_flat'):
                    span=60*1440 if big=='H4' else 15*1440
                    n=sum(ok(l,auto(s,te,tfs,span,gap,minsl,ch),te) for l,s,te in S)
                    print(f"点={'+'.join(tfs):7} 間隔≥{gap/1440:.2g}日 傾き≥{minsl} 選び方={ch:12} → 一致 {n}/{len(S)}")
