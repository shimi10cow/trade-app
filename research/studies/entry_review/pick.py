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
P={'W1':sorted(S['W1'],key=lambda c:c['a']),
   'D1':sorted(take(S['D1'],'cont',5)+take(S['D1'],'flip',4),key=lambda c:c['a']),
   'H4':sorted(take(S['H4'],'cont',4)+take(S['H4'],'flip',4),key=lambda c:c['a'])}
json.dump(P,open(f'{SP}/long20/spots.json','w'))
json.dump([[c['a'],c['b']] for c in P['H4']],open(f'{SP}/long20/win_H4.json','w'))
for k,v in P.items():
    for c in v: print(k,c['kind'],pd.Timestamp(c['brk']*60,unit='s').date(),round(c['days'],1))
