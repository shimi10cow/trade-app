"""Round 1: turn the user's why-not notes into items and see if they separate marks from look-alikes."""
import sys,json,itertools,numpy as np,pandas as pd
sys.argv=[sys.argv[0],sys.argv[1]]
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/checklist.py').read().split('# draft sentence')[0].replace("print(","(lambda *a,**k:None)("))
def frame_idx(tf,t): return F[tf].J.searchsorted(t,'right')-1
def prop(tf,s,te,ext):
    """propulsion TL (DISCRETIONARY_RULES §9) on tf, known at te. returns state, distance of price from the line (ATR of tf)"""
    X=F[tf]; j=frame_idx(tf,te); A=X.atr.values[j]; span=360
    P={}
    for r in DW[tf]['piv']:
        if r[4]>te: break
        P[r[0]]=r
    L=[(frame_idx(tf,r[2]),s*r[3]) for r in P.values() if r[1]==-s]; L=sorted([x for x in L if x[0]>=j-span])
    if len(L)<2: return 'none',None
    Hs=s*X.h.values if s>0 else -X.l.values; Cs=s*X.c.values
    best=None; newest=(-1,False)
    for (a,pa),(b,pb) in itertools.combinations(L[-8:],2):
        if b-a<12: continue
        sl=(pb-pa)/(b-a)
        if sl*6<0.2*A: continue
        if not (Hs[b+1:j+1]>Hs[a:b+1].max()).any(): continue
        xs=np.arange(b+1,j+1); line=lambda x: pa+sl*(x-a)
        br=(Cs[xs]<line(xs)-0.3*A).any() if len(xs) else False
        if b>newest[0]: newest=(b,br)
        if br: continue
        key=(sum(abs(p-line(ix))<=0.3*A for ix,p in L if ix>=a),b)
        if best is None or key>best[0]: best=(key,line(j))
    if best is None: return ('broken' if newest[1] else 'none'),None
    return 'alive',(s*X.c.values[j]-best[1])/A, 
def items(s,te,lines,P=None):
    c=check(s,te,lines,P); H1=F['H1']; i1=frame_idx('H1',te); w=H1.iloc[max(0,i1-24):i1+1]; ext=w.l.min() if s>0 else w.h.max(); A4v=A4(te)
    p4=prop('H4',s,te,ext); p1=prop('H1',s,te,ext)
    d={}
    d['H4 推進TL 生きている']=p4[0]=='alive'
    d['H4 推進TL から遠い(押しの安値が線から2ATR4超)']=p4[0]=='alive' and ((s*ext-(s*F['H4'].c.values[frame_idx('H4',te)]-p4[1]*F['H4'].atr.values[frame_idx('H4',te)]))/A4v>2)
    d['H4 推進TL 割れ']=p4[0]=='broken'
    d['H1 推進TL 生きている']=p1[0]=='alive'
    d['H1 推進TL 割れ']=p1[0]=='broken'
    # backing: something to lean on
    near4=p4[0]=='alive' and abs((s*ext-(s*F['H4'].c.values[frame_idx('H4',te)]-p4[1]*F['H4'].atr.values[frame_idx('H4',te)]))/A4v)<=0.5
    d['背にするものあり(線・出入口・2回反発・H4推進TL)']=c['場所: あなたの支え線'] or c['場所: H4 出入口'] or c['場所: H4 2回反発ライン'] or near4
    # H1 leg before the pullback (extended?)
    lo=pivs('H1',te,-s); hi=pivs('H1',te,s)
    leg=None
    if lo and hi:
        h=max(hi,key=lambda r:r[2]); l0=[r for r in lo if r[2]<h[2]]
        if l0: leg=abs(h[3]-max(l0,key=lambda r:r[2])[3])/A4v
    d['H1 の直前の上げ(下げ)が大きい(3ATR4超)']=leg is not None and leg>3
    d['H4 大きく動いた後(10ATR超)']=c['H4 大きく動いた後(10ATR超)']
    d['H4 同じ向き(自動)']=c['H4 同じ向き']
    d['H1 調整TLブレイク(24h)']=c['終わり: H1 調整TLブレイク(24h)']
    return d
whynot={'EURUSD-17721915':'ok','EURUSD-17783715':'ok','EURUSD-17810610':'ok','EURUSD-17812710':'ok','EURUSD-17831220':'ok'}
J=json.load(open(SP+'/review/data/check_EURUSD.json'))
groups={'▲▼':[], '印なし・入ってもよい':[], '印なし・入らない':[]}
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); L=[l for l in O if l['type'] in('t','b') and l.get('rt',0)<=o.get('rt',te)]
    groups['▲▼'].append(items(s,te,L,o['p1']))
WN=set(sys.stdin.read().split())
Lall=[l for l in O if l['type'] in('t','b')]
for x in J['look']:
    if x['id'] not in WN: continue
    g='印なし・入ってもよい' if x['id'] in whynot else '印なし・入らない'
    groups[g].append(items(x['s'],x['t']+15,Lall))
keys=list(groups['▲▼'][0].keys())
print('|項目|'+'|'.join(f'{g}({len(v)})' for g,v in groups.items())+'|'); print('|---|---|---|---|')
for k in keys: print(f'|{k}|'+'|'.join(f"{sum(r[k] for r in v)}/{len(v)}" for v in groups.values())+'|')
# add the round-1 items to the page's checklist file
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); L=[l for l in O if l['type'] in('t','b') and l.get('rt',0)<=o.get('rt',te)]
    e=J['marks'].get(o['id'])
    if e: have={k for k,_ in e['items']}; e['items']+=[[k,bool(v)] for k,v in items(s,te,L,o['p1']).items() if k not in have]
for x in J['look']:
    have={k for k,_ in x['items']}; x['items']+=[[k,bool(v)] for k,v in items(x['s'],x['t']+15,Lall).items() if k not in have]
open(SP+'/review/data/check_EURUSD.json','w').write(json.dumps(J,ensure_ascii=False,separators=(',',':')))
print('saved',len(J['marks']),len(J['look']))
