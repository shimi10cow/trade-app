import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('cs.py').read().split("gx_=gb((5")[0])
B_=set(A[(A.strategy=='B')].date); r=gb((20,25))|T(-1); r={d for d in r if d<=L1}; print('B',len(r&B_),len(r),[S_(d) for d in sorted(r-B_)],'条件外',[S_(d) for d in sorted(B_-r)])
C_=set(A[A.strategy=='C'].date); r={d for d in fri if d<=L1}; print('C',len(r&C_),len(r),[S_(d) for d in sorted(r-C_)])
E1=set(A[A.strategy=='E'].date); r={d for d in T(-2) if d.weekday()!=4 and d<=L1}; print('E',len(r&E1),len(r),[S_(d) for d in sorted(r-E1)])
G6=set(A[A.strategy=='G6'].date); r={d for d in USH if d in C and d<=L1}; print('G6',len(r&G6),len(r),[S_(d) for d in sorted(r-G6)])
O=pickle.load(open('w25g/pred_all.pkl','rb')); s={(d,p,x) for d,p,x,k in O if k=='S'}; a={(q.date,q.pair,q.dir) for q in A[A.strategy=='S'].itertuples() if q.date<=L1}; print('S',len(s&a),len(s),len(a),[S_(d)+p for d,p,x in sorted(s-a)])
