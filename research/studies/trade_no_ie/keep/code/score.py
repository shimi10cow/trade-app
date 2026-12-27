from c3 import *
sha=pickle.load(open('w25g/pred_apr.pkl','rb')); A=pickle.load(open('w25/lab.pkl','rb')); g=A[(A.date>=dt.date(2025,4,1))&(A.date<=dt.date(2025,4,7))]
act=collections.Counter((r.date,r.pair,r.dir) for r in g.itertuples()); P=collections.Counter((d,p,s) for d,p,s,k in sha); m=act&P
print('actual',sum(act.values()),'pred',sum(P.values()),'hit',sum(m.values())); fs=[k for k in sha if k[3] in 'A A2 A3 B C D N2 E G1 G2 G3 G4 G6 S'.split()]; print('firm pred',len(fs),'hit',sum((d,p,s) in act for d,p,s,k in fs))
print('unpred',[(S_(d),p,s,n) for (d,p,s),n in (act-P).items()]); print('false',[(S_(d),p,s,n) for (d,p,s),n in (P-act).items()])
print(g[['date','pair','dir','lot','r','pl','pips','strategy']].round(3).to_string())
