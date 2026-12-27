import pickle,numpy as np,pandas as pd,datetime as dt,collections,itertools
ch=pickle.load(open('work/ch.pkl','rb'))
hol={dt.date(2025,12,25),dt.date(2026,1,1)}
cal=[x.date() for x in pd.bdate_range('2025-10-15','2026-12-31') if x.date() not in hol]; ix={d:k for k,d in enumerate(cal)}
acc=collections.defaultdict(lambda:collections.defaultdict(list)); bad=[]
mk=collections.defaultdict(collections.Counter); seen=collections.Counter()
for o in ch:
    if not o['d']: continue
    p='NASDAQ100' if 'NASD' in o['pair'] else o['pair']
    dec=100 if 'JPY' in p else 1 if p=='NASDAQ100' else 10000
    ys=[];vs=[]
    for y,a in zip((7,76,146,215),o['ax']):
        a=a.replace(',','')
        if len(a)>=4 and a.isdigit():
            v=int(a)/dec; ys.append(y);vs.append(v)
    # choose consistent pairs
    best=None
    for a,b in itertools.combinations(range(len(ys)),2):
        m=(vs[b]-vs[a])/(ys[b]-ys[a]); c=vs[a]-m*ys[a]
        if m>=0: continue
        ok=sum(abs(m*y+c-v)<abs(m)*2 for y,v in zip(ys,vs))
        if best is None or ok>best[0]: best=(ok,m,c,ys[b]-ys[a])
    if best is None or best[0]<3: bad.append((o['i'],p,o['ax'])); continue
    _,m,c,_=best; t=ix[dt.date(2026,*o['d'])]
    o['m']=m
    for k,z in enumerate(o['C']):
        if z is None: continue
        h,l,a,b,g=z; f=lambda y:m*y+c
        op,cl=(f(b),f(a)) if g else (f(a),f(b))
        acc[p][t-k].append((op,f(h),f(l),cl,g,abs(m)))
    for s,k,y,_ in o['M']: mk[p][(t-int(round(k)),s)]+=1
    for k in range(44): seen[(p,t-k)]+=1
print('bad axis',len(bad),bad[:12])
S={}
for p in acc:
    rows=[]
    for t in sorted(acc[p]):
        A=np.array([x[:4] for x in acc[p][t]]); w=np.array([x[5] for x in acc[p][t]]); g=np.mean([x[4] for x in acc[p][t]])
        q=w<=np.percentile(w,50)*1.01
        rows.append((cal[t],*np.median(A[q],axis=0),g,len(A),(A[:,3].max()-A[:,3].min())/np.median(w),np.median(w)))
    S[p]=pd.DataFrame(rows,columns='date o h l c g n spread_px pxsz'.split()).set_index('date')
    s=S[p]; full=[d for d in cal if s.index[0]<=d<=s.index[-1]]
    print(p,len(s),s.index[0],s.index[-1],'missing',len(full)-len(s),'median close spread px',s.spread_px[s.n>1].median(),'>5px',(s.spread_px>5).sum(),'colour disagreement',((s.g>.1)&(s.g<.9)).sum(),'px',s.pxsz.median())
pickle.dump((S,mk,seen,cal),open('work/ser.pkl','wb'))
u=S['USD/JPY']; print(u.iloc[::20][['o','h','l','c']].round(2))
# pass 2: refit every chart scale against consensus, chronologically, extending
nm=lambda o:'NASDAQ100' if 'NASD' in o['pair'] else o['pair']
S2={}
for p in S:
    cons={cal.index(d):r[['h','l']].values.astype(float) for d,r in S[p].iterrows()}
    for it in range(3):
        acc2=collections.defaultdict(list); nbad=0
        for o in sorted([o for o in ch if o['d'] and nm(o)==p],key=lambda o:o['i']):
            t=ix[dt.date(2026,*o['d'])]; Y=[];V=[]
            for k,z in enumerate(o['C']):
                if z and t-k in cons: Y+=[z[0],z[1]]; V+=list(cons[t-k])
            Y=np.array(Y,float);V=np.array(V)
            if len(Y)<20: nbad+=1; continue
            w=np.ones(len(Y),bool)
            for _ in range(8):
                m,c=np.polyfit(Y[w],V[w],1); r=abs(m*Y+c-V); w=r<=max(np.median(r)*2.5,abs(m)*1.0)
            if np.median(r)>3*abs(m) or m>=0: nbad+=1; continue
            for k,z in enumerate(o['C']):
                if z is None: continue
                h,l,a,b,g=z; f=lambda y:m*y+c
                op,cl=(f(b),f(a)) if g else (f(a),f(b))
                acc2[t-k].append((op,f(h),f(l),cl,abs(m)))
                if t-k not in cons: cons[t-k]=np.array([f(h),f(l)])
        cons={}
        sp=[];rows=[]
        for t in sorted(acc2):
            A=np.array(acc2[t]); q=A[:,4]<=np.percentile(A[:,4],50)*1.01; v=np.median(A[q,:4],axis=0); cons[t]=v[1:3]
            sp.append((A[:,3].max()-A[:,3].min())/np.median(A[:,4])); rows.append((cal[t],*v,len(A)))
    S2[p]=pd.DataFrame(rows,columns='date o h l c n'.split()).set_index('date')
    s=S2[p]; print(p,len(s),s.index[0],s.index[-1],'unfit',nbad,'spread med',round(np.median(sp),2),'max',round(max(sp),1),'jump o-vs-prevc(px-ish)',(s.o-s.c.shift()).abs().median())
pickle.dump((S2,mk,seen,cal),open('work/ser.pkl','wb'))
for p in S2: print(p,S2[p].c.iloc[[0,-1]].round(4).tolist())
# marker vs ledger
d=pd.read_pickle('work/d.pkl'); L=collections.defaultdict(set)
for r in d.itertuples(): L[r.pair].add((r.date.date(),r.dir[0].upper()))
for p in S2:
    got={(cal[t],s) for (t,s),n in mk[p].items() if n>=2 and cal[t]>=dt.date(2026,1,1)}
    print(p,'ledger days',len(L[p]),'marker days',len(got),'marker not in ledger',sorted((str(a),b,mk[p][(cal.index(a),b)]) for a,b in got-L[p])[:8])
