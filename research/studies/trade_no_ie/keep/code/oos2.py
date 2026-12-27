import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('oos.py').read())
FS=set('A A2 A3 B C D N2 E G1 G2 G3 G4 G6 S'.split()); act2={(d,p,s,{'M':'H','N2':'N'}.get(k,k)) for d,p,s,k in act}
un={(dt.date(2025,2,28),'USD/JPY','buy','H'),(dt.date(2025,2,28),'USD/CHF','buy','H')}
for nm,q in(('ほぼ特定',FS),('推測',set('F G5 H J K1 K2 L N'.split()))):
    P=[k for k in O if k[3] in q and k not in un]; a=[k for k in act2 if k[3] in q]; raw={(k[0],k[1],k[2]) for k in act}
    h=[k for k in P if k in act2 or (k[3]=='H' and k[0]==dt.date(2025,3,31) and k[1]=='USD/CHF')]; print(nm,'pred',len(P),'hit',len(h),'actual',len(a),'covered',len([k for k in a if k in O])); print('  miss',[fmtk(k) for k in P if k not in h]); print('  unpred',[fmtk(k) for k in a if k not in O])
