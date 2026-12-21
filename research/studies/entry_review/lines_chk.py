import sys,json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def fr(rule):
    d=m.resample(rule).agg(agg).dropna(); d['J']=server_to_jst_min(pd.DatetimeIndex(d.index)); return d.reset_index(drop=True)
H1=fr('1h'); H4=fr('4h')
def atr(d,n=14):
    pc=d.c.shift(); tr=np.maximum(d.h-d.l,np.maximum((d.h-pc).abs(),(d.l-pc).abs())); return tr.ewm(alpha=1/n).mean().values
H1['atr']=atr(H1); a4=atr(H4)
def A4(t): return a4[H4.J.searchsorted(t,'right')-2]
def ctl(X, s, N, k=2, depth=1.0):
    hi = X.h.values if s > 0 else -X.l.values; lo = X.l.values if s > 0 else -X.h.values; cl = X.c.values if s > 0 else -X.c.values
    at = X.atr.values; mm = len(X); piv = np.zeros(mm, bool)
    for i in range(k, mm - k): piv[i] = hi[i] >= hi[i - k:i + k + 1].max()
    ev = []; used = set()
    for t in range(N, mm):
        w = np.arange(t - N, t - k); pw = w[piv[w]]
        if len(pw) < 2: continue
        a = pw[np.argmax(hi[pw])]
        if a in used: continue
        later = pw[pw > a]
        if not len(later): continue
        sl = (hi[later] - hi[a]) / (later - a); j = later[np.argmax(sl)]; kk = sl.max()
        if kk >= 0 or lo[a:t].min() > hi[a] - depth * at[t - 1]: continue
        seg = np.arange(j + 1, t)
        if len(seg) and np.any(cl[seg] > hi[a] + kk * (seg - a)): used.add(a); continue
        if cl[t] > hi[a] + kk * (t - a): used.add(a); ev.append(t)
    return ev
O=json.load(open(sys.argv[1]))['objs']; f=lambda t: pd.Timestamp(t*60,unit='s').strftime('%y-%m-%d %H:%M')
T0,T1=H1.J.searchsorted(min(o['t1'] for o in O if o['type'] in('pb','ps'))-20*1440), H1.J.searchsorted(max(o['t1'] for o in O if o['type'] in('pb','ps'))+5*1440)
W=H1.iloc[T0:T1].reset_index(drop=True)
# break of the H1 correction line: close crosses back over the down (buy) / up (sell) sloping line
CT={s:W.J.values[ctl(W,s,40)]+60 for s in (1,-1)}   # close time
def val(l,t):
    if l['type']=='b': return (min(l['p1'],l['p2']),max(l['p1'],l['p2']))
    if l.get('t2') is None or l['t2']==l['t1']: return None
    v=l['p1']+(l['p2']-l['p1'])*(t-l['t1'])/(l['t2']-l['t1']); return (v,v)
def support(l,s): return l['type']=='b' or (l['type']=='t' and l.get('t2') and np.sign(l['p2']-l['p1'])==s and l.get('tf') in('H4','D1'))
def corr(l,s):    return l['type']=='t' and l.get('t2') and np.sign(l['p2']-l['p1'])==-s and l.get('tf') in('H1','M15')
def touched(s,t0,t1,lines):
    w=H1[(H1.J>=t0)&(H1.J<t1)]
    if not len(w): return []
    ex=w.l.min() if s>0 else w.h.max(); te=int(w.J.values[np.argmin(w.l.values) if s>0 else np.argmax(w.h.values)]); A=A4(te); out=[]
    for l in lines:
        if not support(l,s) or te<min(l['t1'],l.get('t2') or l['t1']): continue
        if l['type']=='b' and te>max(l['t1'],l['t2'])+5*1440: continue
        v=val(l,te); 
        if v and v[0]-0.3*A<=ex<=v[1]+0.3*A: out.append(l)
    return out
def broke(s,t0,t1,lines):
    out=[]
    for l in lines:
        if not corr(l,s) or max(l['t1'],l['t2'])<t1-5*1440: continue
        w=H1[(H1.J>=max(t0,max(l['t1'],l['t2'])))&(H1.J<t1)]
        for _,r in w.iterrows():
            v=val(l,r.J)[0]
            if (r.c-v)*s>0: out.append(l); break
    return out
marks=[o for o in O if o['type'] in('pb','ps')]
print('■ 各▲▼：置いた時点までに引いた線で説明できるか（直前24h）')
for o in sorted(marks,key=lambda o:o['t1']):
    s=1 if o['type']=='pb' else -1; t=o['t1']; L=[l for l in O if l['type'] in('t','b') and l.get('rt',0)<=o.get('rt',t)]
    sp=touched(s,t-1440,t+60,L); br=broke(s,t-1440,t+120,L); au=[c for c in CT[s] if t-1440<=c<=t+120]
    real=[l for l in sp+br if l.get('rt',0)<=t+60]
    print(f"{'▲' if s>0 else '▼'} {f(t)} 支え線に当たった:{len(sp)}本  自分の調整TLを抜けた:{len(br)}本  自動H1調整TLブレイク:{'あり' if au else 'なし'}  | その時点で既に引いてあった線:{len(real)}  遅れ{(o.get('rt',t)-t)/1440:.1f}d")
# candidates: auto H1 CTL break + pullback touched one of your support lines (all lines, hindsight) in the 24h before
print('\n■ 同じ形が▲▼以外に何回あるか（期間内・自動H1調整TLブレイク＋直前24hにあなたの支え線タッチ）')
Lall=[l for l in O if l['type'] in('t','b')]
DW=json.load(open(f'{SP}/review/data/dow_EURUSD_H4.json'))['st']
def h4(t):
    st=[r for r in DW if r[0]<=t]; return st[-1][1] if st else 0
for s in (1,-1):
    c_all=[c for c in CT[s] if h4(c)==s]; c_sp=[c for c in c_all if touched(s,c-1440,c,Lall)]
    mk=[o['t1'] for o in marks if (o['type']=='pb')==(s>0)]
    hit=lambda C:sum(any(abs(c-t)<=1440 for t in mk) for c in C); got=lambda C:sum(any(abs(c-t)<=1440 for c in C) for t in mk)
    print(f"{'買い' if s>0 else '売り'}: ▲▼{len(mk)}個 | H4同方向の自動ブレイク {len(c_all)}回（うち▲▼の近く {hit(c_all)}）→ ▲▼を拾えた {got(c_all)}/{len(mk)} | ＋支え線タッチ {len(c_sp)}回（うち▲▼の近く {hit(c_sp)}）→ 拾えた {got(c_sp)}/{len(mk)}")
