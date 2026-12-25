"""12/25 (your answers to the 6 TL examples): H4 propulsion TL v4, in bar index.
- origin = the Dow trend origin; line = origin -> newest pullback low (fractal K) that keeps every close on the right side.
- a whole body beyond the line = 'broken (wait for the pullback)'. It is a TRUE break only once the M15 Dow turns against after it (例3).
- if price makes a new high before a true break, redraw from the same origin through the correction low (例1・2・4・6);
  the redrawn line counts from the new high (usable as a basis only then).
- after a true break, the next line starts from the correction low (no flattening, CHART_READING 7-9).
Rows like ptl_EURUSD.json: [from, to, ta, pa, tb, pb, side, true_break or 0]."""
import os,json,numpy as np
exec(open("tlu.py").read().split("R=[]")[0])
K=int(os.environ.get('K','2')); TB=os.environ.get('TB','dow'); R7=os.environ.get('R7','body'); EXT=float(os.environ.get('EXT','30')); GR=int(os.environ.get('GR','12')); TWO=int(os.environ.get('TWO','1')); OLD=int(os.environ.get('OLD','1'))   # r[7] = the visible body break (wait for the pullback); r[8] = the true break
M=json.load(open(f'review/data/dow_EURUSD_M15.json'))['st']; MT=np.array([r[0] for r in M]); MV=np.array([r[1] for r in M])
def m15turn(after,until,tr):
    a,b=MT.searchsorted(after,'right'),MT.searchsorted(until,'right')
    k=np.nonzero(MV[a:b]==-tr)[0]; return int(MT[a+k[0]]) if len(k) else None
def frac(x,i,tr): s=x[i-K:i+K+1]; return x[i]==(s.min() if tr>0 else s.max())
def gen(tf,lo=None,hi=None):
    J,h,l,c,A,L=BAR[tf]; st=DW[tf]['st']; rows=[]
    for si,(ts,tr,pa0,ta0) in enumerate(st):
        if tr not in(1,-1) or (si and st[si-1][1]==tr): continue
        nx=[r[0] for r in st[si+1:] if r[1]!=tr]; tend=nx[0] if nx else int(J[-1])
        if lo and tend<lo or hi and ts>hi: continue
        X=l if tr>0 else h; E=h if tr>0 else l
        ta,pa=int(ta0),float(pa0); ia=J.searchsorted(ta+1)
        i=max(J.searchsorted(ts),ia+K); PTS=[]; cur=None; mode='live'; ext=clow=ci=bb=tb_=None
        def close(t,r7):
            nonlocal cur
            if cur: rows.append([cur[4],int(t),cur[0],cur[1],cur[2],cur[3],tr,int((bb if mode=='broken' and R7=='body' else r7) or 0),int(r7 or 0)]); cur=None
        while i<len(J)-K and J[i]<=tend:
            j=i-K; now=int(J[i])
            if mode=='live':
                if j>ia and frac(X,j,tr) and tr*(X[j]-pa)>0:
                    tb,pb=int(J[j]-L),float(X[j])
                    # 12/25 例6: from the oldest point the line can keep (origin first, then the later points: 1→3, else 2→3)
                    ok=all(tr*(c[k]-LV(tf,ta,pa,tb,pb,J[k]-L))>=0 for k in range(ia+1,i+1))
                    if not ok and OLD:
                        for (qa,qp) in PTS:
                            iq=J.searchsorted(qa+1)
                            if qa<tb and tr*(pb-qp)>0 and all(tr*(c[k]-LV(tf,qa,qp,tb,pb,J[k]-L))>=0 for k in range(iq+1,i+1)):
                                if cur: close(now,0)
                                cur=(qa,qp,tb,pb,now); break
                    if ok: PTS.append((tb,pb))
                    if ok:
                        if TWO and cur and cur[2]>ta:   # 12/25 例6: the line from the previous point to the new one (2→3) is also a line; keep it as its own row until a body breaks it
                            pt,pp=cur[2],cur[3]; ip=J.searchsorted(pt+1)
                            if tr*(pb-pp)>0 and all(tr*(c[k]-LV(tf,pt,pp,tb,pb,J[k]-L))>=0 for k in range(ip+1,i+1)):
                                k=i
                                while k<len(J) and J[k]<=now+EXT*1440 and not BODYOUT(tf,k,LV(tf,pt,pp,tb,pb,J[k]-L),tr): k+=1
                                k=min(k,len(J)-1); rows.append([now,int(J[min(k+GR,len(J)-1)]),pt,pp,tb,pb,tr,int(J[k]) if J[k]<=now+EXT*1440 else 0,0])
                        close(now,0); cur=(ta,pa,tb,pb,now)
                if cur and BODYOUT(tf,i,LV(tf,cur[0],cur[1],cur[2],cur[3],J[i]-L),tr):
                    mode='broken'; bb=now; e=E[ia:i+1]; ext=e.max() if tr>0 else e.min(); clow=X[i]; ci=i; tb_=None
            else:
                if tr*(X[i]-clow)<0: clow=X[i]; ci=i
                if tb_ is None and TB=='m15': tb_=m15turn(bb,now,tr)
                if tr*(c[i]-ext)>0:     # new high
                    close(now,tb_)
                    if tb_ is None and tr*(clow-pa)>0:
                        tcn,pcn=int(J[ci]-L),float(clow)
                        if TWO and PTS:   # 12/25 例6: also the line from the previous point (2→3) — on the next correction price meets the nearer one first
                            pt,pp=PTS[-1]; ip=J.searchsorted(pt+1)
                            if pt<tcn and tr*(pcn-pp)>0 and all(tr*(c[k]-LV(tf,pt,pp,tcn,pcn,J[k]-L))>=0 for k in range(ip+1,ci+1)):
                                k=i
                                while k<len(J) and J[k]<=now+EXT*1440 and not BODYOUT(tf,k,LV(tf,pt,pp,tcn,pcn,J[k]-L),tr): k+=1
                                k=min(k,len(J)-1); rows.append([now,int(J[min(k+GR,len(J)-1)]),pt,pp,tcn,pcn,tr,int(J[k]) if J[k]<=now+EXT*1440 else 0,0])
                        PTS.append((tcn,pcn)); cur=(ta,pa,tcn,pcn,now)
                    else:
                        ta,pa,ia=int(J[ci]-L),float(clow),ci
                    mode='live'
            i+=1
        if cur and mode=='live' and EXT:   # 12/25: a live line outlives the Dow flip (still a resistance / support) until a body breaks it
            k=i
            while k<len(J) and J[k]<=tend+EXT*1440:
                if BODYOUT(tf,k,LV(tf,cur[0],cur[1],cur[2],cur[3],J[k]-L),tr): break
                k+=1
            if k<len(J) and J[k]<=tend+EXT*1440:
                bb=int(J[k]); mode='broken'; close(int(J[min(k+GR,len(J)-1)]),bb)
            else: close(tend+EXT*1440,0)
        close(tend,(tb_ or (tend if TB=='dow' else 0)) if mode=='broken' else 0)
    return rows
if __name__=='__main__':
    P=json.load(open('review/data/ptl_EURUSD.json'))
    for tf in os.environ.get('TFS','H4').split(','):
        P[tf]=[r for r in gen(tf) ]
        print(tf,len(P[tf]))
    json.dump(P,open(os.environ.get('OUT','ptl4.json'),'w'))
