"""v7 (12/25 A1 comments): v6 + the place by H4 wave progress (CHART_READING 6-5..6-8: early in the H4 wave an H1 pullback is fine,
later wait for an H4/D1 place) + lines broken twice are no basis (#5 #6) + no H1 line once the H1 push is broken (H1 Dow against, #2).
env: R1=K (H1 lines only while at most K H4 pullbacks since the wave start; -1 off), R2=1, R3=1"""
import sys,os
R1=int(os.environ.get('R1','-1')); R2=int(os.environ.get('R2','0')); R3=int(os.environ.get('R3','0')); R4=float(os.environ.get('R4','0'))
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
H1J,_,_,H1c,_=bars('1h',60)
S4=DW['H4']['st']; T4=SK['H4']
def wstart(v,t):
    """the wave start: the later of the view change to v and the H4 Dow turn to v"""
    p=[e for e in EV if e[0]<=t]; tv=None
    for e in p[::-1]:
        if e[1]!=v: break
        tv=e[0]
    k=T4.searchsorted(t,'right')-1; th=None
    while k>0 and S4[k][1]==v: th=S4[k][0]; k-=1
    c=[x for x in (tv,th) if x is not None]; return max(c) if c else t
def npull(v,t):
    t0=wstart(v,t); return sum(1 for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[4]>t0)
def nbreaks(r,t,tf,v):
    J,C=(H1J,H1c) if tf=='H1' else (HJ,Hc)
    i0,i1=J.searchsorted(r[4],'right'),J.searchsorted(t,'right'); n=0; out=False
    for i in range(i0,i1):
        lv=lv_at(r,int(J[i])); a=A4[HJ.searchsorted(int(J[i]),'right')-1]
        b=v*(C[i]-lv)<-0.05*a
        if b and not out: n+=1
        out=b
    return n
def base(v,t):
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]
    L=[]; lows=[r for r in P if r[1]==-v]
    if lows: L.append((lows[-1][3],'砦'))
    j=HJ.searchsorted(t,'right')-1
    for r in P:
        if r[1]==v:
            k0=HJ.searchsorted(r[4])
            if k0<j and (v*(Hc[k0:j+1]-r[3])>0).any(): L.append((r[3],'前の高値'))
    early=None
    for tf in AREA:
        for r in PT[tf]:
            if not(r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t)): continue
            if tf=='H1':
                if R3 and h1tr(t)==-v: continue
                if R1>=0:
                    if early is None: early=npull(v,t)<=R1
                    if not early: continue
            if R2 and nbreaks(r,t,tf,v)>=2: continue
            L.append((lv_at(r,t),'推進TL '+tf))
    if R4:
        n=npull(v,t); big=[x for x in L if x[1] in ('推進TL H4','推進TL D1')]; h1=[x for x in L if x[1]=='推進TL H1']; oth=[x for x in L if not x[1].startswith('推進TL')]
        if n<=1: L=oth+h1+([] if R4>=2 else big)
        else: L=oth+big
    return L
_lv=base
yrs=sum((b-a)/525600 for _,a,b in WIN)
E_=[]; USED.clear()
for name,a,b in WIN: E_+=episodes(lambda n,t:uview(t),name,a,b)
ent=[e for e in E_ if e['trig'] not in('失敗','時間切れ') and ct_ok(e['v'],e['te'],'H4',e['t0']) and ct_ok(e['v'],e['te'],'H1',e['t0'])]
got=[o for o in M if any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for e in ent)]
print(f"R1={R1} R2={R2} R3={R3}: 候補 {len(ent)/yrs:.0f}/年、印 {len(got)}/{len(M)}")
if os.environ.get('DUMP'): json.dump([dict(v=e['v'],t0=e['t0'],te=e['te'],line=e['line']) for e in ent],open(os.environ['DUMP'],'w'))
if os.environ.get('TAB'):
    import collections
    T=collections.Counter(); G=collections.Counter()
    for e in ent:
        n=npull(e['v'],e['t0']); ph='初め（H4 の押し 0〜1 回）' if n<=1 else '進んだ（2 回以上）'
        ks=e['line'].split('・'); k='H1 推進TL だけ' if ks==['推進TL H1'] else ('H4・日足の線あり' if any(x in ('推進TL H4','推進TL D1') for x in ks) else ('砦' if '砦' in ks else ('前の高値' if '前の高値' in ks else e['line'])))
        hit=any(e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
        T[(ph,k)]+=1; G[(ph,k)]+=hit
    for key in sorted(T): print(key,'候補',round(T[key]/yrs),'/年  取った',G[key],f'（{G[key]/T[key]:.0%}）')
