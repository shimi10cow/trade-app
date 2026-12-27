"""M15 legs from the M15 swings (finer than the M15 Dow state): after the wave start W, a leg turns when price closes beyond the last M15 counter swing
(the first trigger of that leg); a new leg starts when, after that, a new M15 pullback low forms and is followed by another such break.
Entry in leg 1 = the same entry (delay = entry - first trigger of leg 1). Leg 2+ = a separate (continuation) entry, delay from its own trigger."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase2.py').read().split("E=[]; USED.clear()")[0])
def legs(v,tw,t):
    """list of leg trigger times between tw and t"""
    P=[r for r in PM[:PMK.searchsorted(t,'right')] if r[2]>=tw]
    i0,i1=MJ.searchsorted(tw),MJ.searchsorted(t,'right'); c=Mc*v
    trig=[]; armed=True; lastcounter=None
    for i in range(i0,i1):
        tt=MJ[i]; Q=[r for r in P if r[4]<=tt]
        hs=[r for r in Q if r[1]==v]; ls=[r for r in Q if r[1]==-v]
        if not hs: continue
        h=hs[-1]
        if armed and h[2]>(trig[-1][1] if trig else -1) and c[i]>h[3]*v and c[i-1]<=h[3]*v:
            trig.append((int(tt),h[2])); armed=False
        if not armed and ls and ls[-1][2]>trig[-1][1] and ls[-1][4]<=tt:
            # a new pullback low formed after the break -> the next break starts a new leg
            if lastcounter!=ls[-1][0]: lastcounter=ls[-1][0]; armed=True
    return trig
def info(v,t,t0,a4):
    tw,W=wave(v,t0,t); T=legs(v,tw,t+15)
    if not T: return dict(脚='まだ転換前',遅れ=np.nan,遅れATR4=np.nan)
    n=len(T); ts=T[-1][0]
    j0,j1=MJ.searchsorted(ts,'right')-1,MJ.searchsorted(t,'right')-1
    return dict(脚=('1 本目（同じエントリー）' if n==1 else ('2 本目（別エントリー）' if n==2 else '3 本目以上（別エントリー）')),遅れ=(t-ts)/60,遅れATR4=v*(Mc[j1]-Mc[j0])/a4)
R=[]
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    R.append(dict(info(v,t,t-8*60,a4),誰='あなたの印'))
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
for e in E:
    if e['trig'] in('失敗','時間切れ'): continue
    took=any((1 if o['type']=='pb' else -1)==e['v'] and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
    R.append(dict(info(e['v'],e['te'],e['t0'],e['a4']),誰='候補・取った' if took else '候補・取らなかった'))
X=pd.DataFrame(R); X.to_pickle(f'{SP}/long20/chase5.pkl')
print(pd.crosstab(X.脚,X.誰).to_string()); print()
print(X[X.脚!='まだ転換前'].groupby(['誰','脚']).agg(数=('遅れ','size'),遅れ時間=('遅れ','median'),遅れATR4=('遅れATR4','median')).round(2).to_string())
for nm in ('あなたの印','候補・取らなかった'):
    Y=X[(X.誰==nm)&(X.脚!='まだ転換前')]; print(nm,'遅れ（時間）:',np.round(np.sort(Y.遅れ.values),1).tolist())
