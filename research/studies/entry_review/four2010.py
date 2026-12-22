import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/notes2010.py').read().split("rows=[]")[0])
PV1=DW['H1']['piv']
def known(P,t):
    D={}
    for r in P:
        if r[4]>t: break
        D[r[0]]=r
    return sorted(D.values(),key=lambda r:r[2])
def h4origin(s,t):
    st=DW['H4']['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1
    if i<0 or st[i][1]!=s: return None
    while i>0 and st[i-1][1]==s: i-=1
    return st[i][3]                      # anchor of the protective swing when the H4 trend started = the trend's origin
# (1) drops counted like the user: new extremes in direction s on H1 swings since the H4 trend origin
def drops(s,t):
    o=h4origin(s,t)
    if o is None: return np.nan
    best=None; n=0
    for r in known(PV1,t):
        if r[2]<o or r[1]!=s: continue
        if best is None or s*(r[3]-best)>0: best=r[3]; n+=1
    return n
# (2) a level to lean on: pullback extreme near the H4/H1 protective level (押し安値・戻り高値) or a broken H4 swing (role reversal)
def lean(s,t,tol=0.5):
    e=ext(s,t); A=atr4(t); out=[]
    for tf in ('H4','H1'):
        st=DW[tf]['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1
        if i>=0 and st[i][1]==s and abs(st[i][2]-e)<=tol*A: out.append(tf+'の戻り/押し')
    P=known(PV4,t)
    for r in P[-12:]:
        if r[1]==s and t-r[2]<=30*1440:                                   # an H4 swing low (sell) / high (buy) that price has since broken
            i0=F['H4'].J.searchsorted(r[4]); i1=F['H4'].J.searchsorted(t,'right')
            c=F['H4'].c.values[i0:i1]
            if len(c) and (s*(c-r[3])>0).any() and abs(r[3]-e)<=tol*A: out.append('H4 抜けた安値/高値'); break
    return out
# (3) counter line still unbroken: H1 Dow against and no H1 CTL break / H1 Dow turn toward s within `win` h
def counter_open(s,t,win=24): return trend('H1',t)!=s and not h1_turn(s,t,win)
# (4) higher propulsion line broken against: no live D1/H4 line of side s and one broke in the last `days`
def hi_broken(s,t,days=20):
    for tf in ('D1','H4'):
        br=[r for r in PT[tf] if r[6]==s and r[7] and t-days*1440<=r[7]<=t]
        alive=[r for r in PT[tf] if r[6]==s and r[0]<=t<r[1]]
        if br and not alive: return tf
    return ''
rows=[]
def add(grp,when,s,t):
    r=late(s,t); rows.append(dict(grp=grp,when=when,drops=drops(s,t),d=round(r['d'],1),lean=','.join(lean(s,t)),counter=counter_open(s,t),hib=hi_broken(s,t)))
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    add(LAB.get(g(dd['t'])[:8],'?'),g(dd['t']),dd['s'],dd['t']+15)
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
for o in marks:
    s=1 if o['type']=='pb' else -1; add('▲▼',g(o['t1']),s,o['t1']+TFM.get(o.get('tf') or 'H1',60))
R=pd.DataFrame(rows).sort_values(['grp','when']); print(R.to_string(index=False))
R.to_json(f'{SP}/long20/four2010_feat.json',orient='records',force_ascii=False)
R['G']=R.grp.map(lambda x:x if x in('▲▼','OK','遅い') else 'その他')
def show(name,blk):
    b=R.apply(blk,axis=1); print(f'{name}: 止める ' + ' / '.join(f"{k} {int(b[R.G==k].sum())}/{int((R.G==k).sum())}" for k in ('▲▼','OK','遅い','その他')))
for D in (1.5,2.0):
    for N in (8,10,12): show(f'遅い＝下落 {N} 回以上 かつ 戻りから {D}ATR より遠い',lambda r: r.drops>=N and r.d>D)
show('背なし＝押し安値・戻り高値の近くでない（H4/H1 の戻り・押しのみ）',lambda r: 'の戻り/押し' not in r.lean)
show('背なし＝上＋抜けた H4 の安値・高値',lambda r: r.lean=='')
show('逆の線＝H1 が逆向きで 24h 以内に H1 の転換・調整TL抜けなし',lambda r: r.counter)
show('上位の推進TLを逆に抜けた（20 日以内、生きている線なし）',lambda r: r.hib!='')
print('\n候補（今のきっかけ、押し 1ATR、場所＝H4 の戻り 1ATR か推進TLの流れ 48h）')
RT=max(o.get('rt',0) for o in O if A0<=o['t1']<A1)
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
for name,blk in (('段階ルール（前）',lambda s,t,r: not(r['w']<=1 or r['d']<=1.5)),('遅い＝下落 10 回以上かつ 2ATR より遠い',lambda s,t,r: drops(s,t)>=10 and r['d']>2.0),('止めない',lambda s,t,r: False)):
    cand=[]; last={1:-1e9,-1:-1e9}
    for j in range(len(XJ)):
        t=XJ[j]+15
        if not(A0<=t<min(A1,RT)): continue
        s=view(t)
        if not s or t-last[s]<1440 or not trig2(s,t,-0.5,0) or pushed(s,t)<1.0: continue
        r=late(s,t)
        if not(r['d']<=1.0 or ptl_ctx(s,t,48)) or blk(s,t,r): continue
        last[s]=t; cand.append((s,t))
    cv=sum(any(abs(t-o['t1'])<=12*60 and s==(1 if o['type']=='pb' else -1) for s,t in cand) for o in marks)
    al=[outcome(s,t) for s,t in cand]; nm=[outcome(s,t) for s,t in cand if not hit(t,s)]
    print(f"  {name}: 候補 {len(cand)}、▲▼ を拾えた {cv}/{len(marks)}、全部 +{np.nanmean([a for a,b in al]):.1f}/-{np.nanmean([b for a,b in al]):.1f}、重ならない {len(nm)} 回 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}")
