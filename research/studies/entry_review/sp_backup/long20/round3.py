"""Round 2: propulsion line = newest convex-hull section (CHART_READING 7-13). Broken = a closed body fully beyond the line as it stood the bar before.
After a break: wait until the correction TL of that move is broken (7-10). Compare ▲▼ / look-alikes the user said 'ok' / 'no'."""
import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_hull.py').read().split('res={}')[0])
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
TFM={'M15':15,'H1':60,'H4':240}
CT={tf:{s:F[tf].J.values[ctl(F[tf],s,96 if tf=='M15' else 40)]+TFM[tf] for s in (1,-1)} for tf in ('M15','H1','H4')}
PAR={'H4':(45,2,15),'H1':(8,0.5,3)}      # span days, min section days, look-back for a break (days)
def line_state(tf,s,te):
    span,gap,back=PAR[tf]; X=F[tf]; J=X.J.values; j=np.searchsorted(J,te,'right')-2      # last closed bar
    brk=None
    for k in range(j,max(0,np.searchsorted(J,te-back*1440)),-1):
        Ls=hull_lines(tf,s,J[k],span*1440,gap*1440)              # line as it stood before bar k closed
        if not Ls: continue
        v=Ls[-1]['line'](J[k]); o,c=X.o.values[k],X.c.values[k]
        if (max(o,c)<v) if s>0 else (min(o,c)>v): brk=int(J[k]); break
    Ls=hull_lines(tf,s,te,span*1440,gap*1440)
    A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-2]
    dist=None
    if Ls: v=Ls[-1]['line'](te); dist=(s*(X.c.values[j]-v))/A4
    if brk is None: return 'alive',dist
    ctf=('H1','M15') if tf=='H1' else ('H4',)
    if any(brk<c<=te for t2 in ctf for c in CT[t2][s]): return 'reset',dist     # correction TL broken after the break: ok again
    return 'broken',dist
O=json.load(open(sys.argv[1]))['objs']; marks=sorted([o for o in O if o['type'] in('pb','ps')],key=lambda o:o['t1'])
J0=json.load(open(SP+'/review/data/check_EURUSD.json'))
WN=dict(x.split(':') for x in sys.argv[2].split(','))
groups={'▲▼':[],'印なし・入ってもよい':[],'印なし・入らない':[]}
def feat(s,te):
    h4,d4=line_state('H4',s,te); h1,d1=line_state('H1',s,te)
    return {'H4 推進TL 割れて調整TLまだ':h4=='broken','H4 推進TL 割れ→調整TL抜け':h4=='reset','H4 推進TL 生きている':h4=='alive',
            'H4 推進TLから 2ATR4 超':d4 is not None and d4>2,'H1 推進TL 割れて調整TLまだ':h1=='broken','H1 推進TL 生きている':h1=='alive','H1 推進TL 割れ→調整TL抜け':h1=='reset',
            '待つ（H4 か H1 が割れて調整TLまだ）':h4=='broken' or h1=='broken'}
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); groups['▲▼'].append(feat(s,te))
for x in J0['look']:
    if x['id'] in WN: groups['印なし・入ってもよい' if WN[x['id']]=='ok' else '印なし・入らない'].append(feat(x['s'],x['t']+15))
import itertools
ck={**{k:dict(v['items']) for k,v in J0['marks'].items()},**{x['id']:dict(x['items']) for x in J0['look']}}
rows=[]
for o in marks:
    s=1 if o['type']=='pb' else -1; rows.append(('▲▼',o['id'],s,o['t1']+TFM.get(o.get('tf') or 'H1',60)))
for x in J0['look']:
    if x['id'] in WN: rows.append(('印なし・入ってもよい' if WN[x['id']]=='ok' else '印なし・入らない',x['id'],x['s'],x['t']+15))
G={'▲▼':[],'印なし・入ってもよい':[],'印なし・入らない':[]}
for g,i,s,te in rows:
    h4,d4=line_state('H4',s,te); h1,d1=line_state('H1',s,te); c=ck.get(i,{})
    early=c.get('H4 転換の初動(押し2回目まで)',False)
    sup=c.get('場所: H4 出入口',False) or c.get('場所: H4 2回反発ライン',False) or c.get('場所: あなたの支え線',False)
    h1w=h1=='broken'; h4w=h4=='broken'
    G[g].append({'初動(H4 押し2回目まで)':early,'H4 の水平線を背に(出入口・2回反発・自分の線)':sup,
      'H1 割れて調整TLまだ':h1w,'H4 割れて調整TLまだ':h4w,
      '待つ 案A: 途中で H1 割れ・調整まだ':(not early) and h1w,
      '待つ 案B: 案A かつ 水平線なし':(not early) and h1w and not sup,
      '待つ 案C: 途中で H4 割れ・調整まだ':(not early) and h4w,
      '待つ 案D: 案C かつ 水平線なし':(not early) and h4w and not sup,
      '入る 案E: 水平線あり かつ (初動 か H1 生きている/抜け直し)':sup and (early or not h1w),
      'H4 推進TLから 2ATR4 超':d4 is not None and d4>2})
groups=G
keys=list(groups['▲▼'][0])
print('|項目|'+'|'.join(f'{g}({len(v)})' for g,v in groups.items())+'|'); print('|---|---|---|---|')
for k in keys: print(f'|{k}|'+'|'.join(f"{sum(r[k] for r in v)}/{len(v)}" for v in groups.values())+'|')
