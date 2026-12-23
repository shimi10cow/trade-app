"""Entry candidates v1: in the view, price touches an H4 level (fort = latest H4 swing low/high, a broken previous H4 high/low = return move,
or the H4 propulsion TL), then the M15 Dow turns to the view. Compared with the user's 60 marks (pb/ps). No R."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
MJ,Mh,Ml,Mc,_=bars('15min',15)
P2=json.load(open(f'{SP}/long20/ptl_H4_1.0_0.json'))['H4']
V1=json.load(open(f'{SP}/long20/view_v1.json'))
def at(V,t):
    k=[x for x in V if x[0]<=t]; return k[-1][1] if k else None
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
S4=DW['H4']['st']
def h4tr(t): k=SK['H4'].searchsorted(t,'right')-1; return S4[k][1] if k>=0 else 0
def levels(v,t):
    """(price, kind) of H4 levels on the view side, known at t"""
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    L=[]
    lows=[r for r in P if r[1]==-v]
    if lows: L.append((lows[-1][3],'砦'))
    j=HJ.searchsorted(t,'right')-1
    for r in P:
        if r[1]==v:
            k0=HJ.searchsorted(r[4])
            if k0<j and (v*(Hc[k0:j+1]-r[3])>0).any(): L.append((r[3],'前の高値'))
    for r in P2:
        if r[6]==v and r[4]<=t and (r[7] is None or r[7]>t) and r[1]>=t-1440:
            L.append((r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2]),'推進TL'))
    return L
SM=DW['M15']['st']; MT=[(int(r[0]),r[1]) for k,r in enumerate(SM) if k and r[1]!=SM[k-1][1] and r[1] in(1,-1)]
M=[o for o in O if o['type'] in('pb','ps')]
for src in ('あなたの目線','目線 v1','H4 ダウだけ'):
    C=[]
    for name,a,b in WIN:
        last={1:-1e9,-1:-1e9}
        for t,v in MT:
            if not(a<=t<=b) or t-last[v]<8*60: continue
            view=uview(t) if src=='あなたの目線' else (at(V1[name],t) if src=='目線 v1' else h4tr(t))
            if view!=v: continue
            i0,i1=MJ.searchsorted(t-4*60),MJ.searchsorted(t,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
            a4=A4[HJ.searchsorted(t,'right')-1]
            hit=[k for p,k in levels(v,t) if -0.3*a4<=v*(x-p)<=0.3*a4]
            if hit: C.append((t,v,'・'.join(sorted(set(hit))))); last[v]=t
    got=[o for o in M if any(c[1]==(1 if o['type']=='pb' else -1) and abs(c[0]-o['t1'])<=12*60 for c in C)]
    yrs=sum((b-a)/525600 for _,a,b in WIN)
    print(f"{src}: 候補 {len(C)}（{len(C)/yrs:.0f}/年）、あなたの印 {len(M)} のうち拾えた {len(got)}")
    if src=='目線 v1': CV=C; GV=got
import collections
print('v1 の候補の線の種類:',collections.Counter(c[2] for c in CV).most_common())
miss=[o for o in M if o not in GV]
print('拾えなかった印の理由タグ:',collections.Counter(w for o in miss for w in (o.get('why') or [])).most_common())
json.dump([[int(c[0]),c[1],c[2]] for c in CV],open(f'{SP}/long20/cand_v1.json','w'),ensure_ascii=False)
