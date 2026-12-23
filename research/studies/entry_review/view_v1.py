"""目線 v1 (frozen): base = H4 Dow. Wait when (a) 失速 (stall.py B) or (b) H4 propulsion TL + clean fort / double top overlap (waitrule, 2 of 3),
except inside a D1 range (30-day efficiency <= 0.10). Wait ends when the H4 Dow flips (new view) or price makes a new H4 extreme in the old direction.
Output long20/view_v1.json: [[t, view]] change points, plus agreement with the user's view marks."""
import sys
SRC=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/waitrule.py').read().split("# 1) at the user's")[0]
exec(SRC.replace("CL=float(sys.argv[1]) if len(sys.argv)>1 else 0.3; NB=int(sys.argv[2]) if len(sys.argv)>2 else 2","CL=0.6; NB=3"))
exec("def run"+open(f'{SP}/long20/stall.py').read().split("def run")[1].split("STALL=")[0])
def eff(t,N=30):
    i=DJ.searchsorted(t,'right')-1; return abs(Dc[i]-Dc[i-N])/np.abs(np.diff(Dc[i-N:i+1])).sum()
S4=DW['H4']['st']
def h4tr(t): k=SK['H4'].searchsorted(t,'right')-1; return S4[k][1] if k>=0 else 0
out={}
for name,a,b in WIN:
    ST={}
    for v in (1,-1):
        for e in run(v,a-30*1440,b,'B'):
            if e[2]=='失速': ST[e[1]]=v
    V=[]; cur=None; wait_hi=None; lastsig=-1e9
    for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=int(HJ[i]); tr=h4tr(t)
        if cur is None: cur=tr
        if cur==0:
            if tr!=wv: cur=tr                                   # H4 Dow flipped: new view
            elif wv*(Hc[i]-wait_hi)>0: cur=wv                     # new extreme in the old direction: resume
            else:                                                  # the H4 correction broken (close beyond the last counter swing made in the wait): back to the view (11-7)
                Q=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==wv and r[2]>=wstart]
                if Q and wv*(Hc[i]-Q[-1][3])>0 and wv*(Hc[i-1]-Q[-1][3])<=0: cur=wv
        else:
            if tr==-cur: cur=tr
            elif eff(t)>0.10 and (ST.get(t)==cur or (t-lastsig>1440 and sum(sig(cur,t,t-3*1440))>=2)):
                lastsig=t; wv=cur; cur=0; wstart=t
                P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==wv and r[2]>=t-40*1440]
                wait_hi=(max(r[3]*wv for r in P)*wv) if P else Hc[i]
        if not V or V[-1][1]!=cur: V.append([t,cur])
    out[name]=V
json.dump(out,open(f'{SP}/long20/view_v1.json','w'))
def at(V,t):
    k=[x for x in V if x[0]<=t]; return k[-1][1] if k else None
for name,a,b in WIN:
    V=out[name]; T=range(a,b,240); m=[(uview(t),at(V,t),h4tr(t)) for t in T if uview(t) is not None]
    agree=np.mean([u==x for u,x,_ in m]); base=np.mean([u==h for u,_,h in m])
    waitok=sum(1 for u,x,_ in m if u==0 and x==0)/max(1,sum(1 for u,_,_ in m if u==0))
    print(f"{name}: あなたの目線と一致 v1 {agree:.0%}（H4 ダウだけ {base:.0%}）、あなたの様子見の間に v1 も様子見 {waitok:.0%}、v1 の切り替え {len(V)} 回")
