"""For each of your lines: matched at the time / the same line appears at some other time (timing) / one of its two points is shared / nothing."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tleval3.py').read().split("ok=collections.Counter()")[0])
C=collections.Counter(); late=[]
def d2(r,o,a4): return max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4
for o in O:
    T=max(o['rt'],max(o['t1'],o['t2'])+60); a4=A4[J.searchsorted(T,'right')-1]
    win=[(tf,r) for tf,r in AU if r[1]>T-60*1440 and r[0]<T+60*1440]
    now=[x for x in win if x[1][0]<=T<x[1][1] and d2(x[1],o,a4)<=TOL]
    if now: C['1 その時に一致']+=1; continue
    ev=[x for x in win if d2(x[1],o,a4)<=TOL]
    if ev:
        dt=min((x[1][0]-T)/1440 for x in ev); k='2 同じ線は出るが時刻が違う（'+('自動が遅い' if dt>0 else '自動は先に出て、もう消えていた')+'）'; C[k]+=1; late.append(dt); continue
    pts=[x for x in win if min(abs(fi(x[1][2])-fi(o['t1'])),abs(fi(x[1][2])-fi(o['t2'])),abs(fi(x[1][4])-fi(o['t1'])),abs(fi(x[1][4])-fi(o['t2'])))<=1.5]
    C['3 片方の点だけ同じ線はある' if pts else '4 似た線がまったくない']+=1
for k in sorted(C): print(k,C[k])
if late: print('時刻の差（日、＋は自動が遅い）中央値',np.median(late))
