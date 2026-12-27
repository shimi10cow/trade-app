"""Same flow, but with the USER's own H4 lines (objs type t, tf H4) as the propulsion lines: separates 'is the flow right' from 'are the auto lines right'."""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/flowtest.py').read().split("res=[]")[0])
TL=[o for o in O if o['type']=='t' and o.get('tf','H4')=='H4' and o.get('t2',0)>o.get('t1',0)]
def ul(v,t,back):
    """a user H4 line on the view side, drawn by t, clearly broken (NB closes) within back"""
    for o in TL:
        sl=(o['p2']-o['p1'])/(o['t2']-o['t1'])
        if v*sl<=0 or max(o.get('rt',o['t2']),o['t2'])>t or o['t2']<t-120*1440: continue
        i0,i1=HJ.searchsorted(max(t-back,o['t2'])),HJ.searchsorted(t,'right')
        lv=lambda i:o['p1']+sl*(HJ[i]-240-o['t1'])
        if i0>=NB and v*(Hc[i0-1]-lv(i0-1))<0 and v*(Hc[i0-NB]-lv(i0-NB))<0: continue     # already broken before
        for i in range(max(i0,NB-1),i1):
            if all(v*(Hc[i-q]-lv(i-q))<0 for q in range(NB)): return True
    return False
def fire(u,t,ER,mode):
    st=state(u,t,ER); back=3*1440
    if st=='レンジ': return st, rangebreak(u,t) or d1trend(t)==-u and SK['D1'][SK['D1'].searchsorted(t,'right')-1]>t-back
    a=ul(u,t,back); b,c=e2(u,t,back),e3(u,t,back)
    if mode=='線だけ': return st,a
    if st=='余地あり': return st, a and (b or c)
    return st, a+b+c>=2
sw=[E[0] for k,E in enumerate(EV) if k and EV[k-1][1] in(1,-1) and E[1]!=EV[k-1][1] and any(a<=E[0]<=b for _,a,b in WIN)]
print('あなたの H4 の線',len(TL),'本')
for mode in ('線だけ','フロー'):
  for nb in (2,4):
    NB=nb; F=[]
    for name,a,b in WIN:
        last=-1e9
        for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
            t=HJ[i]; u=uview(t)
            if u not in(1,-1) or t-last<3*1440: continue
            st,ok=fire(u,t,0.10,mode)
            if ok: last=t; F.append((t,u,st,any(e[1]!=u for e in EV if t-12*60<=e[0]<=t+2*1440)))
    caught=[e for e in sw if any(e-2*1440<=t<=e+12*60 for t,_,_,_ in F)]
    print(f"{mode} 本数{nb}: 鳴った {len(F)}、あなたも変えた {sum(x[3] for x in F)}、変えた所を拾えた {len(caught)}/{len(sw)}")
    if mode=='フロー' and nb==4: print(pd.DataFrame([dict(when=f(t),目線=u,日足の形=s,あなたも変えた=c) for t,u,s,c in F]).to_string(index=False)); print('拾えなかった:',[f(e)[:8] for e in sw if e not in caught])
