import json,sys,datetime,statistics as st
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC)
for fn in sys.argv[1:]:
    K=json.load(open(fn)); n=len(K)
    print(f"== {fn}  {n} 件")
    def row(name,L):
        if not L: return
        m=[e['mfe'] for e in L]
        r=lambda x:sum(1 for v in m if v>=x)/len(m)
        print(f"  {name:14s} {len(L):3d}件  損切り幅 中央 {st.median(e['Ra4'] for e in L):.2f}ATR4・{st.median(e['R'] for e in L)*1e4:.0f}pips | 損切り前に届いた 1R {r(1):.0%} 2R {r(2):.0%} 3R {r(3):.0%} 5R {r(5):.0%} | 伸び 中央 {st.median(m):.1f}R")
    row('全部',K)
    for y in sorted(set(f(e['te']).year for e in K)): row(str(y),[e for e in K if f(e['te']).year==y])
    for s,nm in ((1,'買い'),(-1,'売り')): row(nm,[e for e in K if e['v']==s])
