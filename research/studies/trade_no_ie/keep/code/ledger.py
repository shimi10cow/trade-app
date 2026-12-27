import cv2,numpy as np,json,re,collections,csv
P9=['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/GBP','EUR/JPY','GBP/JPY']
E=[e for e in json.load(open('work/parsed.json')) if e['i']>=4]; D=json.load(open('work/dig.json'))
IM={e['i']:cv2.imread(f"data/trades/trade_{e['i']:03d}.jpg").max(axis=2).astype(np.float32) for e in E}
nz=lambda A:(A-A.mean())/(A.std()+1e-6)
items=[]
for e in E:
    for k,x in enumerate(e['rows']):
        y=644+int(round(k*43.8)); R=IM[e['i']][y+4:y+37]
        items.append((e,k,x,nz(R[4:29,5:112]).ravel(),nz(R[4:29,137:174]).ravel()))
def cls(vecs,labs,ok):
    T={}
    for l in set(x for x in labs if ok(x)):
        s=[v for v,q in zip(vecs,labs) if q==l]
        if len(s)>2: T[l]=np.median(s,axis=0)
    K=list(T);S=np.array(vecs)@np.array([nz(T[k]) for k in K]).T/len(vecs[0])
    return [K[j] for j in S.argmax(1)],S.max(1)
labs=['NASDAQ100' if 'NASD' in it[2][0] else it[2][0] for it in items]
pl,ps=cls([i[3] for i in items],labs,lambda x:'?' not in x)
dl,ds=cls([i[4] for i in items],[i[2][1] for i in items],lambda x:x in 'SB')
print('min corr',ps.min(),ds.min(),collections.Counter(pl))
print('others',[l for l in set(labs) if '?' in l][:10])
rows=collections.defaultdict(dict)
conf=[(i[0]['i'],i[1],i[2][0],p) for i,p in zip(items,pl) if i[2][0] in P9 and i[2][0]!=p]; print('pair conflicts',conf)
conf=[(i[0]['i'],i[1],i[2][1],p) for i,p in zip(items,dl) if i[2][1] in 'SB' and i[2][1]!=p]; print('dir conflicts',conf)
pl=[i[2][0] if i[2][0] in P9 else p for i,p in zip(items,pl)]
for it,p,d in zip(items,pl,dl):
    e,k,x=it[:3]; L=D[f"lot({e['i']}, {k})"][0]; Q=D[f"pl({e['i']}, {k})"][0]
    st=x[3]
    rows[e['i']][k]=[p,d,int(L[:3])/100 if len(L)>=3 else None,st,(int(Q) if st=='W' else -int(Q)) if st!='O' and Q else None]
# merge by date
days=collections.OrderedDict()
for e in E: days.setdefault(tuple(e['d']),[]).append(e)
print('dates monotone',list(days)==sorted(days),len(days))
def lotok(a,b): return a is None or b is None or abs(a-b)<.005
led=[];prevcnt=0;prevbal=3099795;issues=[]
for d,fr in days.items():
    S=[] # list of vote lists
    for e in fr:
        r=[rows[e['i']][k] for k in sorted(rows[e['i']])]
        q=D[f"n({e['i']},)"][0]; q=q[:-1] if len(q)>1 and q[-1]=='4' else q; off=int(q or 0)-len(r)
        if off<0 or off>12: print('bad n',e['i'],q,len(r)); off=max(0,len(S)-len(r))
        while len(S)<off: S.append([])
        for j,x in enumerate(r):
            if off+j<len(S): S[off+j].append(x)
            else: S.append([x])
    mc=lambda v:collections.Counter(x for x in v if x is not None).most_common(1)[0][0] if any(x is not None for x in v) else None
    T=[(mc([x[0] for x in s]),mc([x[1] for x in s]),mc([x[2] for x in s]),mc([x[4] for x in s])) for s in S]
    led.append([d,T,fr])

sv={'+':1}
start={}
for d,fr in days.items():
    v=[]
    for e in fr:
        q=D[f"day({e['i']},)"][0]; B=int(D[f"bal({e['i']},)"][0])
        if e['dsg']==0 and int(q or 0)!=0: print('sign?',e['i'],q)
        v.append(B-int(q or 0)*e['dsg'])
    start[d]=collections.Counter(v).most_common(1)[0][0]
    if len(set(v))>1: print('start var',d,v)

ks=list(days); out=[]; tot=0
def cs(fr):
    e=fr[0]; r=rows[e['i']]; q=D[f"n({e['i']},)"][0]; q=q[:-1] if len(q)>1 and q[-1]=='4' else q
    off=max(0,int(q or len(r))-len(r)); return int(D[f"cnt({e['i']},)"][0])-off-sum(x[3]!='O' for x in r.values())
for a,(d,T,fr) in enumerate(led):
    c0=cs(fr); c1=cs(led[a+1][2]) if a+1<len(led) else 617
    unseen=c1-c0-len(T); nx=start[ks[a+1]] if a+1<len(ks) else None
    T=[list(t) for t in T]; src=['screen']*len(T); miss=[j for j,t in enumerate(T) if t[3] is None]
    diff=None if nx is None else nx-start[d]-sum(t[3] or 0 for t in T)
    if unseen==0 and len(miss)==1 and diff is not None: T[miss[0]][3]=diff; src[miss[0]]='from_balance'; diff=0
    if unseen or diff or any(None in t for t in T): print('CHECK',d,[f['i'] for f in fr],'c0',c0,'k',len(T),'unseen',unseen,'diff',diff,T)
    out.append(dict(d=d,frames=[f['i'] for f in fr],T=T,src=src,start=start[d],c0=c0,unseen=unseen,diff=diff)); tot+=len(T)+unseen
W=[t[3] for o in out for t in o['T'] if t[3] is not None]
print('TOTAL',tot,'seen',sum(len(o['T']) for o in out),'pl known',len(W),'wins',sum(w>0 for w in W),'losses',sum(w<=0 for w in W))
json.dump(out,open('work/led.json','w'))
