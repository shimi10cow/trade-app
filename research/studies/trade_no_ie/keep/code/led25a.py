import json,re,collections,csv
R=json.load(open('w25/raw.json'))+json.load(open('w25g/gap.json'))+json.load(open('w25g/apr.json')); _k=lambda r:(lambda m:(int(m[1]),int(m[2]),int(r['cnt'] or 0),int(r['n'] or 0)))(re.search(r'(\d+)月(\d+)日',r['date'])); R.sort(key=_k); days=collections.OrderedDict(); I=lambda s:int(s) if s else 0
for r in R:
    m=re.search(r'(\d+)月(\d+)日',r['date']); days.setdefault((int(m[1]),int(m[2])),[]).append(r)
print(len(days),'monotone',list(days)==sorted(days))
mc=lambda v:(lambda c:c.most_common(1)[0][0] if c else None)(collections.Counter(x for x in v if x is not None))
ks=list(days); out=[]; n=0; info=[]
def cs(fr):
    e=fr[0]; off=max(0,I(e['n'])-len(e['rows'])); return I(e['cnt'])-off-sum(x[3]!='O' for x in e['rows'])
st={d:mc([I(r['bal'])-I(r['day'])*r['dsg'] for r in fr]) for d,fr in days.items()}
for a,(d,fr) in enumerate(days.items()):
    S=collections.defaultdict(list)
    for e in fr:
        off=max(0,I(e['n'])-len(e['rows']))
        for j,x in enumerate(e['rows']): S[off+j].append(x)
    N=max(S)+1; T=[[mc([x[c] for x in S[j]]) for c in(0,1,2,4)] for j in range(N)]
    c0=cs(fr); c1=cs(days[ks[a+1]]) if a+1<len(ks) else 611; un=c1-c0-N; nx=st[ks[a+1]] if a+1<len(ks) else 3099795
    miss=[j for j in range(N) if T[j][3] is None]; src=['screen']*N; diff=nx-st[d]-sum(t[3] or 0 for t in T)
    if un==0 and len(miss)==1 and T[miss[0]][0]: T[miss[0]][3]=diff; src[miss[0]]='from_balance'; diff=0
    if d==(12,10) and T[0][3]==788: T[0][3]=44788; diff-=44000
    if un or abs(diff)>1 or any(None in t for t in T): print('CHECK',d,[r['i'] for r in fr],'c0',c0,'N',N,'c1',c1,'unseen',un,'diff',diff,T)
    for j,t in enumerate(T): out.append(dict(date=f'2025-{d[0]:02d}-{d[1]:02d}',pair=t[0] or '',dir={'S':'sell','B':'buy'}.get(t[1],''),lot=t[2] or '',pl='' if t[3] is None else t[3],pl_source=src[j],seq=j+1,day_start_balance=st[d]))
    for u in range(max(0,un)): out.append(dict(date=f'2025-{d[0]:02d}-{d[1]:02d}',pair='',dir='',lot='',pl=diff if un==1 and not miss else '',pl_source='unseen_between_frames',seq='',day_start_balance=st[d]))
for k,r in enumerate(out): r['no']=k+1
P=[r['pl'] for r in out if r['pl']!='']; print('rows',len(out),'win',sum(p>0 for p in P),'loss',sum(p<=0 for p in P),'end',1000000+sum(P),collections.Counter(r['pl_source'] for r in out))
w=csv.DictWriter(open('w25/trades.csv','w'),['no','date','pair','dir','lot','pl','pl_source','seq','day_start_balance']);w.writeheader();w.writerows(out)
