"""Your lines that share only one point with an auto line: which point, and how does your other point differ?"""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tleval3.py').read().split("ok=collections.Counter()")[0])
f=lambda t:__import__('datetime').datetime.fromtimestamp(t*60,__import__('datetime').UTC).strftime('%y-%m-%d %H:%M')
def d2(r,o,a4): return max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4
C=collections.Counter()
for o in O:
    T=max(o['rt'],max(o['t1'],o['t2'])+60); a4=A4[J.searchsorted(T,'right')-1]
    win=[(tf,r) for tf,r in AU if r[1]>T-60*1440 and r[0]<T+60*1440]
    if any(d2(r,o,a4)<=TOL for tf,r in win): continue
    u1,u2=sorted([(o['t1'],o['p1']),(o['t2'],o['p2'])])
    best=None
    for tf,r in win:
        for ut,up,which in ((u1,'',1),(u2,'',2)):
            pass
        for (ut,up),w in ((u1,'1点目'),(u2,'2点目')):
            for at,ap in ((r[2],r[3]),(r[4],r[5])):
                if abs(fi(at)-fi(ut))<=1.5 and abs(ap-up)<=0.15*a4:
                    other_u=u2 if w=='1点目' else u1; other_a=(r[4],r[5]) if at==r[2] else (r[2],r[3])
                    best=(w,tf,other_u,other_a,r)
    if not best: C['共有なし']+=1; continue
    w,tf,ou,oa,r=best; dt=(oa[0]-ou[0])/1440
    k=f"同じなのは{w}・もう片方は自動の方が{'後（新しい山谷）' if dt>0 else '前（古い山谷）'}"
    C[k]+=1; print(o['tf'],tf,k,f"あなた {f(ou[0])} {ou[1]:.5f} / 自動 {f(oa[0])} {oa[1]:.5f}")
print(dict(C))
