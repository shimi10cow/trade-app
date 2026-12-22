import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/late2010.py').read().split("WN=json.load")[0])
H1=F['H1']
def ptl_ctx(s,t,win=48,tol=0.5,tfs=('D1','H4','H1')):
    """the user's way (12/22): an auto propulsion line was touched (H1 low within tol ATR4) in the last `win` hours,
    the line is still alive now (not broken), i.e. the turn/correction after the reaction is happening above it."""
    A=atr4(t); i0=H1.J.searchsorted(t-win*60); i1=H1.J.searchsorted(t-60,'right')
    J1=H1.J.values[i0:i1]; ex=(H1.l.values if s>0 else H1.h.values)[i0:i1]
    out=[]
    for tf in tfs:
        for r in PT[tf]:
            if r[6]!=s or not(r[0]<=t<r[1]) or r[0]>t-1: continue
            m=(J1>=r[0])
            if not m.any(): continue
            v=r[3]+(r[5]-r[3])/(r[4]-r[2])*(J1[m]-r[2])
            if (abs(ex[m]-v)<=tol*A).any(): out.append(tf); break
    return out
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
print('▲▼ に当たる数')
for win in (4,24,48,96):
    n=sum(bool(ptl_ctx(1 if o['type']=='pb' else -1,o['t1']+TFM.get(o.get('tf') or 'H1',60),win)) for o in marks)
    print(f'  自動の推進TLに過去 {win} 時間以内に触れていて、線がまだ生きている：{n}/{len(marks)}')
n=sum(any('推進' in w for w in (o.get('why') or [])) for o in marks); print('  （あなたが「推進TL」を根拠にした ▲▼：',n,'）')
for o in marks:
    if any('推進' in w for w in (o.get('why') or [])):
        s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
        print('   ',g(o['t1']),'4h',ptl_ctx(s,te,4),'48h',ptl_ctx(s,te,48),'96h',ptl_ctx(s,te,96))
print('\n候補（今のきっかけ、押し 1ATR 以上、段階ルール）、場所の決め方ごと')
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1)
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
stage=lambda r: r['w']<=1 or r['d']<=1.5
PL={'H4 の戻り（1ATR）':lambda s,t,r: r['d']<=1.0,
    '推進TLの流れ（48h）':lambda s,t,r: bool(ptl_ctx(s,t,48)),
    'H4 の戻り か 推進TLの流れ（48h）':lambda s,t,r: r['d']<=1.0 or bool(ptl_ctx(s,t,48)),
    'H4 の戻り か 推進TLの流れ（96h）':lambda s,t,r: r['d']<=1.0 or bool(ptl_ctx(s,t,96))}
for pn,pf in PL.items():
    cand=[]; last={1:-1e9,-1:-1e9}
    for j in range(len(XJ)):
        t=XJ[j]+15
        if not(A0<=t<min(A1,RT)): continue
        s=view(t)
        if not s or t-last[s]<1440 or not trig2(s,t,-0.5,0) or pushed(s,t)<1.0: continue
        r=late(s,t)
        if not stage(r) or not pf(s,t,r): continue
        last[s]=t; cand.append((s,t))
    cv=sum(any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for s,t in cand) for o in marks)
    al=[outcome(s,t) for s,t in cand]; nm=[outcome(s,t) for s,t in cand if not hit(t,s)]
    print(f"  {pn}: 候補 {len(cand)}、▲▼ を拾えた {cv}/{len(marks)}、全部 +{np.nanmean([a for a,b in al]):.1f}/-{np.nanmean([b for a,b in al]):.1f}、重ならない {len(nm)} 回 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}")
