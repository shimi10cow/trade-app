exec(open('mkchk5.py').read().split("out=[]")[0])
for e in sorted([e for e in ent if A<=e['t0']<=B],key=lambda e:e['t0'])[:15]:
    v,te=e['v'],e['te']
    for tf in ('D1','H4'):
        R=[r for r in PT[tf] if r[6]==v and r[0]<=te<r[1]]
        print(tf,len(R),[(bool(r[7] and r[7]<=te), tl_conf(r,v)<=te) for r in R])
