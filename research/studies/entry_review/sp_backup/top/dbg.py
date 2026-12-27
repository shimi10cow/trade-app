exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
for e in sorted([e for e in ent if A<=e['t0']<=B],key=lambda e:e['t0'])[:6]:
    v=e['v']
    for tf in ('H4','H1','M15'):
        C=[r for r in CT[tf] if r[6]==v and r[2]>=e['t0']-3*1440 and r[2]<=e['te']]
        print(f(e['t0']),f(e['te']),tf,len(C),[(f(r[0]),f(r[2]),f(r[4]),f(r[7]) if r[7] else 0) for r in C[-2:]])
