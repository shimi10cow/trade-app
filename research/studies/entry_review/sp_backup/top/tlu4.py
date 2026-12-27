exec(open('tlu.py').read().split("R=[]")[0])
import re
W=json.load(open('db10/whynot.json'))
def ctx(o):
    m=re.match(r'EURUSD-Q(\d+)e(\d+)',o.get('chk') or '')
    return (int(m.group(1)),int(m.group(2))) if m else None
S=[]
for o in U:
    c=ctx(o)
    if not c: continue
    t0,te=c; J,h,l,cc,A,L=BAR[o['tf']]; v=side(o,J,h,l)
    s=(W.get(o['chk']) or {}).get('s')
    if s is None:
        continue
    ub=brk(o['tf'],o['t1'],o['p1'],o['t2'],o['p2'],v)
    S.append(dict(o=o,v=v,s=s,te=te,t0=t0,prop=(v==s),alive=not(ub and ub<=te),ub=ub))
print(len(S),collections.Counter((x['o']['tf'],'推進' if x['prop'] else '調整','生きている' if x['alive'] else '割れている') for x in S))
json.dump([dict(x,o=x['o']) for x in S],open('tlu4.json','w'))
