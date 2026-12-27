import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('predall.py').read().split('mk={')[0])
from chk0 import R as RR,mdl
UJ='USD/JPY'; big=A[(A.pair==UJ)&(A.r>.55)&(A.date<=dt.date(2026,12,24))]; print('n big',len(big),collections.Counter(big.strategy))
# G4: calendars
bank=JPH|{dt.date(y,12,31) for y in(2025,2026)}
cal={'平日':bd,'日本祝日除く':{k:[d for d in v if d not in JPH] for k,v in bd.items()},'日本祝日+12/31除く':{k:[d for d in v if d not in bank] for k,v in bd.items()},'米祝日除く':{k:[d for d in v if d not in USH] for k,v in bd.items()},'日米除く':{k:[d for d in v if d not in USH|bank] for k,v in bd.items()}}
bb=set(big[big.dir=='buy'].date)
for n_,c in cal.items():
    s={v[-3] for v in c.values() if len(v)>5}; s={d for d in s if d<=dt.date(2026,12,24)}; print('G4',n_,len(s&bb),'/',len(s),'miss',[S_(d) for d in sorted(s-bb)])
S3={v[-3] for v in cal['日本祝日+12/31除く'].values() if len(v)>5}
# time check: G4 hours vs G5 hours on the moved days
q=big[(big.dir=='buy')&big.date.isin(S3)]
print('G4 time',[(S_(d),round(float(a),1),round(float(b),1),round(p,1)) for d,a,b,p in zip(q.date,mdl(q,*RR['G4'])[0],mdl(q,*RR['G5'])[0],q.pips)])
q=big[(big.dir=='sell')&(big.date==dt.date(2025,12,31))]; print('12/31',[(k,round(float(mdl(q,*RR[k])[0][0]),1)) for k in('G1','G3','G5')],q.pips.values)
