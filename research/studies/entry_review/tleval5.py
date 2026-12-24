"""12/25 user comments: the break counts only once your 2nd point is a confirmed swing on its TF (Dow known time) and within
20 days of when you drew it (a break months later, after you dropped the line, does not count).
12/24 user: what matters is that the line is on the chart when it breaks. For each of your 71 replay lines: its break = the first candle
body that closes beyond it after its 2nd point (on its TF; if none within 60 days, the time you drew it). Match = an auto line that is on
show at that moment and within TOL x ATR(H4) of yours at both points."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tleval3.py').read().split("ok=collections.Counter()")[0])
FR={}
for tf,rule in (('H1','1h'),('H4','4h'),('D1','1D')):
    Y=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': Y=Y[Y.index.dayofweek<5]
    JJ=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc=Y.c.shift(); AA=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
    FR[tf]=(JJ,Y.o.values,Y.h.values,Y.l.values,Y.c.values,AA,{'H1':60,'H4':240,'D1':1440}[tf])
SNAP=bool(int(__import__('os').environ.get('SNAP','0')))
TFATR=bool(int(__import__('os').environ.get('TFATR','0')))   # 12/25: 0.3 x ATR of the line's own TF (a D1 line is judged with D1 ATR)
DOW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv'] for tf in ('H1','H4','D1')}
def brk(o):
    JJ,Op,H,L,Cl,AA,bar=FR[o['tf']]; (ta,pa),(tb,pb)=sorted([(o['t1'],o['p1']),(o['t2'],o['p2'])]); a=JJ.searchsorted(ta,'right')-1; b=JJ.searchsorted(tb,'right')-1
    if b<=a: return None
    v=lambda i:pa+(pb-pa)*(i-a)/(b-a)
    sup=np.median([L[i]-v(i) for i in range(a,b+1)])>np.median([v(i)-H[i] for i in range(a,b+1)])
    kn=[r[4] for r in DOW[o['tf']] if abs(r[2]-tb)<=bar and r[4]] ; k0=JJ.searchsorted(min(kn) if kn else tb+3*bar,'left')
    lim=min(o['rt']+20*1440,o.get('rend') or 1e12)
    for i in range(max(b+1,k0),len(JJ)):
        if JJ[i]>lim: break
        bo=min(Op[i],Cl[i]) if sup else max(Op[i],Cl[i])
        if (bo<v(i)-0.05*AA[i]) if sup else (bo>v(i)+0.05*AA[i]): return int(JJ[i])+bar
    return None
ok=collections.Counter(); n=collections.Counter(); alive=[]; MISS=[]
for o in O:
    Tb=brk(o); T=Tb or max(o['rt'],max(o['t1'],o['t2'])+60); a4=A4[J.searchsorted(T,'right')-1] if not TFATR else FR[o['tf']][5][FR[o['tf']][0].searchsorted(T,'right')-1]
    cand=[(tf,r) for tf,r in AU if r[0]<=T<=r[1]+1]; alive.append(len(cand))
    if SNAP:                                                     # 12/25: count in your line's own TF bars (a D1 point drawn on the H4 bar of the same day is the same D1 point)
        JT=FR[o['tf']][0]; g=lambda t:JT.searchsorted(t,'right')-1
        def vv(r,t): a,b=g(r[2]),g(r[4]); return r[3]+(r[5]-r[3])*(g(t)-a)/max(1,b-a) if b>a else 1e9
        hit=[tf for tf,r in cand if max(abs(vv(r,o['t1'])-o['p1']),abs(vv(r,o['t2'])-o['p2']))/a4<=TOL]
    else: hit=[tf for tf,r in cand if max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4<=TOL]
    n[o['tf']]+=1; ok[o['tf']]+=bool(hit); ok['same']+=o['tf'] in hit
    if not hit: MISS.append((o,T))
print(f"割れた時に出ていた：一致 {sum(ok[k] for k in ('D1','H4','H1'))}/{len(O)}（日足 {ok['D1']}/{n['D1']}・H4 {ok['H4']}/{n['H4']}・H1 {ok['H1']}/{n['H1']}、時間足も同じ {ok['same']}）、その時に出ていた自動の線 平均 {np.mean(alive):.1f} 本")
