import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptlctx2010.py').read().split("marks=sorted")[0])
WN=json.load(open(f'{SP}/db9/whynot.json'))
# my reading of the 27 notes (2010): OK = entry fine / not bad; else main reason
LAB={'10-01-28':'OK','10-02-10':'OK','10-02-22':'OK','10-02-23':'OK','10-02-25':'OK','10-04-05':'OK','10-05-03':'OK','10-05-21':'OK',
 '10-01-29':'遅い','10-02-02':'遅い','10-02-12':'遅い','10-02-16':'遅い','10-02-18':'遅い','10-02-26':'遅い','10-03-29':'遅い','10-05-19':'遅い','10-05-20':'遅い',
 '10-04-07':'背なし','10-04-13':'背なし','10-05-12':'背なし',
 '10-04-15':'逆の線を抜けてない','10-04-26':'逆の線を抜けてない','10-04-30':'逆の線を抜けてない',
 '10-03-01':'上位の推進TLを逆に抜けた','10-03-03':'上位の推進TLを逆に抜けた','10-04-09':'上位の水平で反発中'}
H1st=DW['H1']['st']; H1T=np.array([r[0] for r in H1st])
def h1_turn(s,t,win=24):        # H1 Dow turned to s, or H1 CTL broke toward s, within win hours
    i=np.searchsorted(H1T,t,'right')-1
    fl=any(H1st[k][1]==s and H1st[k-1][1]!=s and t-win*60<=H1st[k][0]<=t for k in range(max(1,i-30),i+1))
    return fl or bool(((CT1[s]>t-win*60)&(CT1[s]<=t)).any())
def ptl_broken(s,t,days=5):     # a D1/H4 auto propulsion line in the view direction broke in the last `days` and no live one of that TF now
    out=[]
    for tf in ('D1','H4'):
        br=any(r[6]==s and r[7] and t-days*1440<=r[7]<=t for r in PT[tf]); alive=any(r[6]==s and r[0]<=t<r[1] for r in PT[tf])
        if br and not alive: out.append(tf)
    return out
def feat(s,t):
    r=late(s,t); return dict(w=r['w'],d=round(r['d'],1),h1same=trend('H1',t)==s,h1turn=h1_turn(s,t),brk=','.join(ptl_broken(s,t)),ctx=','.join(ptl_ctx(s,t,48)))
rows=[]
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    k=g(dd['t'])[:8]; rows.append(dict(grp=LAB.get(k,'?'),when=g(dd['t']),**feat(dd['s'],dd['t']+15)))
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
for o in marks:
    s=1 if o['type']=='pb' else -1; rows.append(dict(grp='▲▼',when=g(o['t1']),**feat(s,o['t1']+TFM.get(o.get('tf') or 'H1',60))))
R=pd.DataFrame(rows).sort_values(['grp','when']); print(R.to_string(index=False))
R.to_json(f'{SP}/long20/notes2010_feat.json',orient='records',force_ascii=False)
# --- origin variants for the H4 wave count
VV=[o for o in V if not o.get('del')]
def vstart_merged(s,t,gap=3*1440):
    """earliest mark of side s in the current run, ignoring 様子見 and opposite flips shorter than `gap`"""
    ty='tu' if s>0 else 'td'; L=[o for o in VV if o['t1']<=t]
    if not L or L[-1]['type']!=ty: return None
    k=len(L)-1; start=L[k]['t1']
    while k>0:
        prev=L[k-1]
        if prev['type']==ty: start=prev['t1']; k-=1; continue
        if L[k]['t1']-prev['t1']<gap or prev['type']=='tn': k-=1; continue
        break
    return start
def h4start(s,t):
    st=DW['H4']['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1
    if i<0 or st[i][1]!=s: return None
    while i>0 and st[i-1][1]==s: i-=1
    return st[i][0]
def waves_from(s,t,t0):
    if t0 is None: return np.nan
    P={}
    for r in PV4:
        if r[4]>t: break
        P[r[0]]=r
    return len([r for r in P.values() if r[1]==-s and r[2]>=t0])
for r in rows:
    pass
rows2=[]
def add(grp,when,s,t):
    a=vstart_merged(s,t); b=h4start(s,t); c=min([x for x in (a,b) if x] or [None]) if (a or b) else None
    rows2.append(dict(grp=grp,when=when,w_view=waves_from(s,t,vstart(t)),w_merged=waves_from(s,t,a),w_auto=waves_from(s,t,b),w_min=waves_from(s,t,c),d=round(late(s,t)['d'],1)))
for i,dd in WN.items():
    if dd.get('t',0)<A0: continue
    add(LAB.get(g(dd['t'])[:8],'?'),g(dd['t']),dd['s'],dd['t']+15)
for o in marks:
    s=1 if o['type']=='pb' else -1; add('▲▼',g(o['t1']),s,o['t1']+TFM.get(o.get('tf') or 'H1',60))
R2=pd.DataFrame(rows2).sort_values(['grp','when']); print(R2.to_string(index=False))
grp=lambda x:'▲▼' if x=='▲▼' else ('OK' if x=='OK' else ('遅い' if x=='遅い' else 'その他の入らない'))
R2['G']=R2.grp.map(grp)
for col in ('w_view','w_merged','w_auto','w_min'):
  for W in (1,2,3):
    for D in (1.0,1.5):
        ok=(R2[col]<=W)|(R2.d<=D)
        print(col,f'押し{W}回以内 か 戻り{D}以内:',' / '.join(f"{k} {int(ok[R2.G==k].sum())}/{int((R2.G==k).sum())}" for k in ('▲▼','OK','遅い','その他の入らない')))
