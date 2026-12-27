"""status agreement: at hourly times from your line's 2nd point to 2 days after its break, is 'the propulsion TL alive' the same?"""
import sys
import re; src=re.split(r"\n(?:exec\(\"|)G=\{tf",open(sys.argv[1]).read())[0]; exec(src)
G={tf:gen(tf) for tf in ('H4','H1')}
def cur_alive(tf,v,t,lines):
    q=[x for x in lines if x[4]==v and x[6]<=t]
    if not q: return False
    x=max(q,key=lambda x:x[6]); return x[5] is None or x[5]>t
def pt_alive(tf,v,t):
    q=[r for r in PT[tf] if r[6]==v and r[4]<=t]
    if not q: return False
    r=max(q,key=lambda r:r[4]); return not(r[7] and r[7]<=t)
res=collections.defaultdict(lambda:[0,0,0])
for o in U:
    tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
    ub=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v) or o['t2']+10*1440
    for t in range(o['t2']+L,min(ub+2*1440,o['t2']+15*1440),60):
        u=t<ub; res[tf][2]+=1
        res[tf][0]+=cur_alive(tf,v,t,G[tf])==u; res[tf][1]+=pt_alive(tf,v,t)==u
for tf,(a,b,n) in res.items(): print(tf,f'新 {100*a/n:.0f}%  今 {100*b/n:.0f}%  ({n} 時間)')
