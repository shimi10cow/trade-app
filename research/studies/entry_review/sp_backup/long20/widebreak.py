"""Only the WIDEST alive H4 propulsion line counts (comments 12/23: a steeper line breaking is not enough while the gentle one holds).
For each H4 Dow trend: lines (new point-2 rule) of that side; the widest = the one with the earliest first point; its clear break
(close >=0.6 ATR4 beyond, or 3 closes beyond) after it was shown."""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/waitrule.py').read().split("# 1) at the user's")[0].replace("CL=float(sys.argv[1]) if len(sys.argv)>1 else 0.3; NB=int(sys.argv[2]) if len(sys.argv)>2 else 2","CL=0.6; NB=3"))
S=DW['H4']['st']; WB=[]
k=0
while k<len(S):
    tr=S[k][1]; k2=k
    while k2+1<len(S) and S[k2+1][1]==tr: k2+=1
    t0=S[k][0]; t1=S[k2+1][0] if k2+1<len(S) else 10**9
    L=[r for r in P2 if r[6]==tr and t0<=r[0]<t1]
    if L:
        r=min(L,key=lambda r:r[2])
        for i in range(HJ.searchsorted(r[0]),min(len(HJ),HJ.searchsorted(t1+10*1440))):
            if clear(tr,i,r[3]+(r[5]-r[3])/(r[4]-r[2])*(HJ[i]-240-r[2])): WB.append((int(HJ[i]),tr)); break
    k=k2+1
def wide(v,t,back): return any(s==v and t-back<b<=t for b,s in WB)
rows=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,_) in enumerate(E):
        if not k: continue
        pv=E[k-1][1]
        if pv==0 or v==pv: continue
        back=min(5*1440,t+240-E[k-1][0]); rows.append(dict(when=f(t),次=('様子見' if v==0 else '反対'),広い線=wide(pv,t+240,back),ダブル=e3(pv,t+240,back)))
X=pd.DataFrame(rows); print('あなたが変えた 28 回：広い線の割れ',X.広い線.sum(),'｜ 広い線かダブル',(X.広い線|X.ダブル).sum())
fires=[]
for name,a,b in WIN:
    for bt,s in WB:
        if a<=bt<=b and uview(bt)==s:
            fires.append(dict(when=f(bt),変えた=any(e[1]!=s for e in EV if bt-1440<=e[0]<=bt+2*1440)))
F=pd.DataFrame(fires); print('目線中に広い線が割れた',len(F),'回、2 日以内にあなたも変えた',F.変えた.sum()); print(F.to_string(index=False))
