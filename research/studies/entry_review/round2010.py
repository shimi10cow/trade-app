import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/push2010.py').read().split("marks=sorted")[0])
WN=json.load(open(f'{SP}/db7/whynot.json')); LK={x['id']:x for x in json.load(open(f'{SP}/review/data/check_EURUSD.json'))['look']}
OK={'EURUSD-21062205','EURUSD-21071025','EURUSD-21079620','EURUSD-21081330','EURUSD-21083445'}
def h4info(s,t):
    st=DW['H4']['st']; T=[r[0] for r in st]; i=np.searchsorted(T,t,'right')-1
    if i<0 or st[i][1]!=s: return np.nan,np.nan
    k=i
    while k>0 and st[k-1][1]==s: k-=1
    tc=st[k][0]; prot=st[i][2]
    tv=vstart(t) or tc
    piv=[r for r in DW['H4']['piv'] if tv<=r[2] and r[4]<=t and r[1]==-s]   # H4 pullbacks since the user's view turned          # swing extremes in the trend direction after the turn = waves
    e=ext(s,t); return abs(prot-e)/atr4(t), len({r[0] for r in piv})
def feats(s,t):
    d,w=h4info(s,t); return dict(prot=d,waves=w,h1=trend('H1',t)==s,push=pushed(s,t))
G={'▲▼':[],'入ってもよい':[],'入らない':[]}
for o in O:
    if o['type'] in('pb','ps') and A0<=o['t1']<A1: s=1 if o['type']=='pb' else -1; G['▲▼'].append(feats(s,o['t1']+TFM.get(o.get('tf') or 'H1',60)))
for i,d in WN.items():
    if d.get('t',0)<A0: continue
    nt=d.get('note') or ''
    G['入らない' if ('遅い' in nt or '厳しい' in nt) else '入ってもよい'].append(feats(d['s'],d['t']+15))
for g,R in G.items():
    import pandas as pd; R=pd.DataFrame(R)
    print(f"{g}({len(R)}) | H4 の戻り高値（押し安値）までの距離 中央 {R.prot.median():.1f}ATR、1.5 以内 {(R.prot<=1.5).sum()}/{R.prot.notna().sum()} | 目線を変えてからの H4 の押し（戻り）の数 中央 {R.waves.median():.0f}、2 以下 {(R.waves<=2).sum()}/{R.waves.notna().sum()} | H1 ダウ同じ向き {R.h1.sum()}/{len(R)} | 押し 中央 {R.push.median():.1f}")
print('\nルール案：目線を変えてから H4 の押しが 2 回以内（初め）なら入ってよい。それより後は H4 の戻り高値（押し安値）から 1.5ATR 以内まで戻った時だけ')
rule=lambda F_: (F_['waves']<=2) or (F_['prot']<=1.5)
for g,R in G.items(): print(f"  {g}: 通る {sum(bool(rule(r)) for r in R)}/{len(R)}")
C=json.load(open(f'{SP}/long20/cand2010_p1.0.json')); mk=[o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1]
hit=lambda t,s: any(abs(o['t1']-t)<=12*60 and (1 if o['type']=='pb' else -1)==s for o in mk)
a=[];b=[]
for s,t,_,_ in C:
    if hit(t,s): continue
    (a if rule(feats(s,t)) else b).append(outcome(s,t))
print(f"  ▲▼ と重ならない候補 {len(a)+len(b)}：通る {len(a)} 回 5日 +{np.nanmean([x for x,y in a]):.1f}/-{np.nanmean([y for x,y in a]):.1f}、落ちる {len(b)} 回 +{np.nanmean([x for x,y in b]):.1f}/-{np.nanmean([y for x,y in b]):.1f}")
