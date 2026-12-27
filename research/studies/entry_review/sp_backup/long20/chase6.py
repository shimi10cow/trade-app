"""12/24 user correction of the leg count. Leg 1 starts at the first of the three M15 triggers (Dow turn / double / correction TL break) after the wave start.
Inside the leg highs and lows step up. The leg ends when a LOWER M15 high forms (切り下げ, a double-top-like shape; the swing low need not be broken).
A rise that negates it (close beyond that lower high) starts the next leg = a separate entry."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase2.py').read().split("E=[]; USED.clear()")[0])
def legs(v,tw,W,t,a4):
    r=trig(v,tw,t,W,a4)
    if not r or r[1]=='失敗': return []
    L=[r[0]]; i=MJ.searchsorted(r[0],'right'); i1=MJ.searchsorted(t,'right'); c=Mc*v
    while i<i1:
        tt=MJ[i]; P=[q for q in PM[:PMK.searchsorted(tt,'right')] if q[2]>=L[-1]-4*60 and q[1]==v]
        lh=None
        for a,b in zip(P,P[1:]):
            if b[2]>L[-1] and v*(b[3]-a[3])<0: lh=b
        if lh is not None:
            j=i
            while j<i1 and c[j]<=lh[3]*v: j+=1
            if j>=i1: break
            L.append(int(MJ[j])); i=j+1; continue
        i+=1
    return L
def info(v,t,t0,a4):
    tw,W=wave(v,t0,t); T=legs(v,tw,W,t+15,a4)
    if not T: return dict(脚='まだ転換前',遅れ=np.nan,遅れATR4=np.nan,T=[],tw=tw)
    n=len(T); ts=T[-1]
    j0,j1=MJ.searchsorted(ts,'right')-1,MJ.searchsorted(t,'right')-1
    return dict(脚=('1 本目（同じエントリー）' if n==1 else ('2 本目（別エントリー）' if n==2 else '3 本目以上（別エントリー）')),遅れ=(t-ts)/60,遅れATR4=v*(Mc[j1]-Mc[j0])/a4,T=T,tw=tw)
if __name__=='__main__' or True:
    R=[]
    for o in M:
        v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
        R.append(dict(info(v,t,t-8*60,a4),誰='あなたの印',t=t,v=v))
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
    for e in E:
        if e['trig'] in('失敗','時間切れ'): continue
        took=any((1 if o['type']=='pb' else -1)==e['v'] and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
        R.append(dict(info(e['v'],e['te'],e['t0'],e['a4']),誰='候補・取った' if took else '候補・取らなかった',t=e['te'],v=e['v']))
    X=pd.DataFrame(R); X.drop(columns=['T']).to_pickle(f'{SP}/long20/chase6.pkl'); XX=X
    print(pd.crosstab(X.脚,X.誰).to_string()); print()
    print(X[X.脚!='まだ転換前'].groupby(['誰','脚']).agg(数=('遅れ','size'),遅れ時間=('遅れ','median'),遅れATR4=('遅れATR4','median')).round(2).to_string())
    Y=X[(X.誰=='あなたの印')&(X.脚!='まだ転換前')]; print('あなたの印 遅れ（時間）:',np.round(np.sort(Y.遅れ.values),1).tolist())
