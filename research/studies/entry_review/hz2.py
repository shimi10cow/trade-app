"""12/25 horizontal lines, redone (A1 round 2).
砦 (buy): the most recent H4 high that price closed above; the lowest H4 low between that high and the close that broke it
  (= the low the high update came from). Gone once an H4 close is beyond it.
前の高値 (buy): that same broken high; a return-move level only until an H4 close goes back through it by HZTOL ATR.
Needs P4, PK, HJ, Hc, Hh, Hl, A4 (exec after cand_v6's set-up). Sell is the mirror."""
import os
HZTOL=float(os.environ.get('HZTOL','0.3')); PHTR=int(os.environ.get('PHTR','0')); TRDIR=int(os.environ.get('TRDIR','0')); PHDAYS=float(os.environ.get('PHDAYS','0'))
def hz_new(v,t):
    j=HJ.searchsorted(t,'right')-1
    if j<2: return []
    H=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==v and r[2]>=t-120*1440]
    out=[]
    for r in H[::-1]:
        k0=HJ.searchsorted(r[2],'right')
        if k0>j: continue
        br=[k for k in range(k0,j+1) if v*(Hc[k]-r[3])>0]
        if not br: continue
        kb=br[0]; ka=HJ.searchsorted(r[2])
        a=A4[j]
        if int(os.environ.get('TORI','1'))==2:
            # 12/25: the stronghold is an H4 Dow low (not an H1-level low): the most extreme H4 low pivot between that high and the break
            Lw=[q for q in P4[:PK['H4'].searchsorted(t,'right')] if q[1]==-v and r[2]<q[2]<=HJ[kb]]
            s=(min(q[3] for q in Lw) if v>0 else max(q[3] for q in Lw)) if Lw else None
        else:
            seg=(Hl if v>0 else Hh)[ka:kb+1]; s=seg.min() if v>0 else seg.max()
        # 12/27 TRDIR (user: 「これは厳密には砦ではない。ダブルトップとかの場合。ダブルトップ砦と言おう。一旦エントリーなし、今後検討」):
        #  no 砦 while the H4 Dow is against the entry (a small H4 swing broken inside the opposite trend)
        _tr=(not TRDIR) or S4[T4.searchsorted(t,'right')-1][1]==v
        if _tr and s is not None and not (v*(Hc[kb:j+1]-s)<0).any(): out.append((float(s),'砦')); GEV[('砦',round(float(s),5))]=dict(ev=int(HJ[kb]),hi=int(r[2]))
        # 12/27 PHTR (user: 「前の高値で入るときはトレンドが方向に続くとき、それがレジサポとなってエントリーするところ。逆でエントリーするんやったら違う」
        #  W3 2006-03-15): the high was made, and broken, while the H4 Dow was in the entry direction
        _ph=(not PHTR) or (S4[T4.searchsorted(r[2],'right')-1][1]==v and S4[T4.searchsorted(HJ[kb],'right')-1][1]==v)
        # 12/28 PHDAYS (user: 「出入口と前の高値は 10 日、それでいい」): 前の高値 only up to PHDAYS days after the H4 close that broke it (0 = no limit)
        _pd=PHDAYS<=0 or t-HJ[kb]<=PHDAYS*1440
        if _ph and _pd and not (v*(Hc[kb:j+1]-r[3])<-HZTOL*a).any(): out.append((float(r[3]),'前の高値')); GEV[('前の高値',round(float(r[3]),5))]=dict(ev=int(HJ[kb]),hi=int(r[2]))
        break
    return out
def hz_old(v,t):
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    L=[]; lows=[r for r in P if r[1]==-v]
    if lows: L.append((lows[-1][3],'砦'))
    j=HJ.searchsorted(t,'right')-1
    for r in P:
        if r[1]==v:
            k0=HJ.searchsorted(r[4])
            if k0<j and (v*(Hc[k0:j+1]-r[3])>0).any(): L.append((r[3],'前の高値'))
    return L
