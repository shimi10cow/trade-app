"""2010 round: how much of the user's ▲▼ can the parts we have reproduce (view + place + trigger), and how many extra places they fire."""
import sys,json,datetime,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
A0,A1=int(sys.argv[2]),int(sys.argv[3])              # JST minutes window to study
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def fr(rule):
    d=(m if rule=='15min' else m.resample(rule).agg(agg).dropna()).copy(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); d=d.reset_index(drop=True)
    d=d[(d.J>=A0-120*1440)&(d.J<=A1+10*1440)].reset_index(drop=True)
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); d['atr']=tr.ewm(alpha=1/14).mean().values; return d
F={'M15':fr('15min'),'H1':fr('1h'),'H4':fr('4h'),'D1':fr('1D')}; TFM={'M15':15,'H1':60,'H4':240,'D1':1440}
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')) for tf in TFM}
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))
O=[o for o in json.load(open(sys.argv[1]))['objs'] if not o.get('del')]
def trend(tf,t):
    st=DW[tf]['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1; return st[i][1] if i>=0 else 0
V=sorted([o for o in O if o['type'] in('tu','td','tn')],key=lambda o:o['t1'])
def view(t):
    v=None
    for o in V:
        if o['t1']<=t: v={'tu':1,'td':-1,'tn':0}[o['type']]
    return v
def atr4(t): X=F['H4']; return X.atr.values[max(0,X.J.searchsorted(t,'right')-2)]
def ctl(X,s,N,k=2,depth=1.0):
    hi=X.h.values if s>0 else -X.l.values; lo=X.l.values if s>0 else -X.h.values; cl=X.c.values if s>0 else -X.c.values
    at=X.atr.values; mm=len(X); piv=np.zeros(mm,bool)
    for i in range(k,mm-k): piv[i]=hi[i]>=hi[i-k:i+k+1].max()
    ev=[]; used=set()
    for t in range(N,mm):
        w=np.arange(t-N,t-k); pw=w[piv[w]]
        if len(pw)<2: continue
        a=pw[np.argmax(hi[pw])]
        if a in used: continue
        later=pw[pw>a]
        if not len(later): continue
        sl=(hi[later]-hi[a])/(later-a); j=later[np.argmax(sl)]; kk=sl.max()
        if kk>=0 or lo[a:t].min()>hi[a]-depth*at[t-1]: continue
        seg=np.arange(j+1,t)
        if len(seg) and np.any(cl[seg]>hi[a]+kk*(seg-a)): used.add(a); continue
        if cl[t]>hi[a]+kk*(t-a): used.add(a); ev.append(t)
    return ev
# a correction line broken in direction s: highs falling into a pullback in an up move are broken upward -> buy trigger
CT={s:np.array(F['M15'].J.values[ctl(F['M15'],s,96)])+15 for s in (1,-1)}
def flips(tf):
    st=DW[tf]['st']; return {s:np.array([st[i][0] for i in range(1,len(st)) if st[i][1]==s and st[i-1][1]!=s]) for s in (1,-1)}
FL15=flips('M15')
def trig(s,t,win=240):
    a=CT[s]; b=FL15[s]; return bool(((a>t-win)&(a<=t)).any() or ((b>t-win)&(b<=t)).any())
def ext(s,t,win=240):
    X=F['M15']; j=X.J.searchsorted(t,'right'); i=X.J.searchsorted(t-win,'right'); return (X.l.values[i:j].min() if s>0 else X.h.values[i:j].max())
def near_auto(s,t,tol=0.5):
    e=ext(s,t); A=atr4(t); out=[]
    for tf in ('D1','H4','H1'):
        for r in PT[tf]:
            if r[0]<=t<r[1] and r[6]==s:
                v=r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2])
                if abs(e-v)<=tol*A: out.append(tf)
    return out
def near_user(s,t,tol=0.3,cut=None):
    e=ext(s,t); A=atr4(t); out=[]
    for l in O:
        if l['type'] not in('t','b') or l.get('rt',0)>(cut or t) or (l.get('rend') and l['rend']<=t): continue
        if l['type']=='b':
            lo,hi=sorted([l['p1'],l.get('p2',l['p1'])])
            if lo-tol*A<=e<=hi+tol*A: out.append('帯'+(l.get('tf') or ''))
        elif l.get('t2') and l['t2']!=l['t1']:
            if t<min(l['t1'],l['t2']): continue
            v=l['p1']+(l['p2']-l['p1'])/(l['t2']-l['t1'])*(t-l['t1'])
            if abs(e-v)<=tol*A: out.append('線'+(l.get('tf') or ''))
    return out
def outcome(s,t,days=5):
    X=F['M15']; j=X.J.searchsorted(t,'right'); k=X.J.searchsorted(t+days*1440,'right'); c0=X.c.values[j-1]; A=atr4(t)
    if k<=j: return (np.nan,np.nan)
    up=(X.h.values[j:k].max()-c0)/A; dn=(c0-X.l.values[j:k].min())/A
    return (up,dn) if s>0 else (dn,up)
g=lambda t:datetime.datetime.utcfromtimestamp(t*60).strftime('%m-%d %H:%M')
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
print(f'== ▲▼ {len(marks)} 個')
rows=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    na,nu=near_auto(s,te),near_user(s,te,cut=max(te,o.get('rt',te))); tg=trig(s,te); v=view(te); u,d=outcome(s,te)
    rows.append(dict(v=v==s,h4=trend('H4',te)==s,d1=trend('D1',te)==s,h1=trend('H1',te)==s,auto=bool(na),user=bool(nu),place=bool(na or nu),trig=tg,u=u,d=d))
    print(('▲' if s>0 else '▼'),g(o['t1']),o.get('tf'),f"目線{'○' if v==s else '×' if v is not None else '-'} H4{'○' if trend('H4',te)==s else '×'} 日足{'○' if trend('D1',te)==s else '×'} | 自動線 {','.join(na) or '-'} | 自分の線 {','.join(sorted(set(nu))) or '-'} | きっかけ{'○' if tg else '×'} | 5日 +{u:.1f}/-{d:.1f}")
R=pd.DataFrame(rows); print('\n一致率:',{k:f"{R[k].mean():.0%}" for k in ['v','h4','d1','h1','auto','user','place','trig']}, f"5日 平均 +{R.u.mean():.1f}/-{R.d.mean():.1f}")
# candidates: user view + place (auto line or own line) + trigger, one per 24 h per side
X=F['M15']; J=X.J.values; cand=[]; last={1:-1e9,-1:-1e9}
for j in range(len(X)):
    t=J[j]+15
    if not(A0<=t<A1): continue
    v=view(t)
    if not v: continue
    s=v
    if t-last[s]<1440 or not trig(s,t,30): continue
    na,nu=near_auto(s,t),near_user(s,t)
    if not(na or nu): continue
    last[s]=t; cand.append((s,t,na,nu))
hit=lambda t,s: any(abs(o['t1']-t)<=6*60 and (1 if o['type']=='pb' else -1)==s for o in marks)
cov=sum(any(abs(c[1]-(o['t1']))<=6*60 and c[0]==(1 if o['type']=='pb' else -1) for c in cand) for o in marks)
cu=[outcome(s,t) for s,t,_,_ in cand]; nm=[outcome(s,t) for s,t,_,_ in cand if not hit(t,s)]
print(f"\n== 自動の候補（あなたの目線＋線の近く＋M15 のきっかけ、24 時間に 1 回）：{len(cand)} 回")
print(f"   ▲▼ を拾えた {cov}/{len(marks)}（±6 時間）")
print(f"   ▲▼ と重ならない候補 {len(nm)} 回：5日 平均 +{np.nanmean([a for a,b in nm]):.1f}/-{np.nanmean([b for a,b in nm]):.1f}")
json.dump([[int(s),int(t),na,nu] for s,t,na,nu in cand],open(f'{SP}/long20/cand2010.json','w'))
print('\n== 場所が見つからなかった ▲▼：一番近い自分の帯・線（距離は H4 ATR、引いた時がリプレイの今より後なら「後」）')
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    if near_auto(s,te) or near_user(s,te): continue
    e=ext(s,te); A=atr4(te); best=[]
    for l in O:
        if l['type'] not in('t','b'): continue
        if l['type']=='b': lo,hi=sorted([l['p1'],l.get('p2',l['p1'])]); d=0 if lo<=e<=hi else min(abs(e-lo),abs(e-hi))
        elif l.get('t2') and l['t2']!=l['t1'] and te>=min(l['t1'],l['t2']): d=abs(e-(l['p1']+(l['p2']-l['p1'])/(l['t2']-l['t1'])*(te-l['t1'])))
        else: continue
        best.append((d/A,l['type']+(l.get('tf') or ''),'後' if l.get('rt',0)>te else ('終' if l.get('rend') and l['rend']<=te else '')))
    best.sort(); print(('▲' if s>0 else '▼'),g(o['t1']),o.get('why'),' / '.join(f'{d:.2f}{k}{x}' for d,k,x in best[:3]))

d=[(o.get('rt',o['t1'])-o['t1'])/1440 for o in marks]
print('\n== ▲▼ を置いた時のリプレイの位置：その足から', ' '.join(f'{x:.1f}' for x in d), '日後')
