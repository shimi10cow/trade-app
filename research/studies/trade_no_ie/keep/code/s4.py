from s1 import *
F=pd.read_pickle('w25/F.pkl'); G=F[F.wd.between(1,3)]; fp=G[~G.y]
print('Tue-Thu rule',len(G),'hit',G.y.sum()); print(G.groupby('yr').y.agg(['sum','size']))
print('actual by weekday',collections.Counter(d.weekday() for d,_,_ in act))
print(fp[['d','p','s','h','m','mv6','atrpct','npair']].round(3).to_string())
k=set(zip(F.d,F.p,F.s)); print('actual but not in rule',[(S_(d),p,s,round(v)) for (d,p,s),v in act.items() if (d,p,s) not in k])
print('unseen trades on fp dates', [(str(d),int(((A.date==d)&A.r.isna()).sum()),int((A.date==d).sum())) for d in sorted(set(fp.d))])
