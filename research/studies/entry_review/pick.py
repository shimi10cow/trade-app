import json
SP='/tmp/claude-0/s/784052288241/scratchpad'
S=json.load(open(f'{SP}/long20/spots_all.json'))
import pandas as pd
def yr(t): return pd.Timestamp(t*60,unit='s').year
def take(C,kind,n):
    C=sorted([c for c in C if c['kind']==kind],key=lambda c:-c['days']); out=[]; ys=set()
    for c in C:
        if yr(c['brk']) in ys: continue
        out.append(c); ys.add(yr(c['brk']))
        if len(out)==n: break
    return out
def free(C,H):   # 12/26 (user): the lower timeframe should show its own, finer places, not the ones the higher timeframe already shows
    return [c for c in C if not any(c['a']<h['b'] and h['a']<c['b'] for h in H)]
def even(C,n):
    C=sorted(C,key=lambda c:c['a']); return [C[int(i*len(C)/n)] for i in range(n)] if len(C)>n else C
WALL=S['W1']; DF=free(S['D1'],WALL)
P0={'W1':sorted(S['W1'],key=lambda c:c['a']),
   'D1':sorted(take(DF,'cont',5)+take(DF,'flip',4),key=lambda c:c['a'])}
P=dict(P0); P['H4']=even(free([c for c in S['H4'] if c['kind']=='dow'],S['D1']),8)
json.dump(P,open(f'{SP}/long20/spots.json','w'))
json.dump([[c['a'],c['b']] for c in P['H4']],open(f'{SP}/long20/win_H4.json','w'))
for k,v in P.items():
    for c in v: print(k,c['kind'],pd.Timestamp(c['brk']*60,unit='s').date(),round(c['days'],1))
