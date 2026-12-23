"""Variant after the diagnosis: when 2 signals overlap the user switches on the FIRST close beyond the line. Lines usable even if drawn later (upper bound)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/flowuser.py').read().split("print('あなたの H4")[0])
def ul2(v,t,back,usert):
    for o in TL:
        sl=(o['p2']-o['p1'])/(o['t2']-o['t1'])
        if v*sl<=0 or o['t2']>t or o['t2']<t-120*1440: continue
        if usert and max(o.get('rt',0),o['t2'])>t: continue
        lv=lambda i:o['p1']+sl*(HJ[i]-240-o['t1'])
        i0,i1=HJ.searchsorted(max(t-back,o['t2'])),HJ.searchsorted(t,'right')
        for i in range(i0,i1):
            if v*(Hc[i]-lv(i))<0 and v*(Hc[i-1]-lv(i-1))>=0: return True
    return False
for usert in (True,False):
  for need in (1,2):
    F=[]
    for name,a,b in WIN:
        last=-1e9
        for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
            t=HJ[i]; u=uview(t)
            if u not in(1,-1) or t-last<3*1440: continue
            NB=1; s=ul2(u,t,240,usert)          # the line broke on THIS bar
            if not s: continue
            NB=4; n=1+e2(u,t,3*1440)+e3(u,t,3*1440)
            if n>=need: last=t; F.append((t,u,any(e[1]!=u for e in EV if t-12*60<=e[0]<=t+2*1440)))
    caught=[e for e in sw if any(e-2*1440<=t<=e+12*60 for t,_,_ in F)]
    print(f"{'引いた時点まで' if usert else '後から引いた線も'}・{'線だけ' if need==1 else '線＋砦かダブル'}: 鳴った {len(F)}、あなたも変えた {sum(x[2] for x in F)}、変えた所を拾えた {len(caught)}/{len(sw)}")
