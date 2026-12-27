from s1 import *
# exits: use minute path for every trade with an entry hour (first hour |3h move|>=.88ATR same dir); compare stop/target/time exits
A_=pd.read_pickle('w25/final.pkl'); S=A_[(A_.strategy=='S')&A_.pips.notna()&(A_.date<=L_)]; W=[]
for x in S.itertuples():
    if x.date not in days: continue
    i=days.index(x.date); v=V[x.pair][i]; at=tr(x.pair).rolling(14).mean().shift(1).get(x.date)*mult(x.pair); s=1 if x.dir=='buy' else -1
    hs=[h for h in range(15,24) if s*(v[h+8]-v[h+5])/at>=.86]
    if not hs: continue
    h=hs[0]; q=px(x.pair,[x.date],'JST',np.arange(h*60,cap[i]+1,1))[0]; W.append((x,s*(q-q[0]),at,h,cap[i]-h*60))
def ex(sl,tp,T,tol=3):
    n=0; bad=[]
    for x,q,at,h,c in W:
        q=q[:min(T,c)+1]; z=q[-1]; a=np.where(q<=-sl*at)[0]; b=np.where(q>=tp*at)[0]; a0=a[0] if len(a) else 9**9; b0=b[0] if len(b) else 9**9
        if a0<b0: z=-sl*at
        elif b0<a0: z=tp*at
        e=z-2.3-x.pips; ok=abs(e)<tol; n+=ok
        if not ok: bad.append((str(x.date),x.pair,x.dir,round(x.pips),round(z-2.3),h,round(at)))
    return n,bad
print('対象',len(W)); R=sorted(((ex(sl,tp,T)[0],sl,tp,T) for sl in(.3,.4,.5,.6,.7,.75,.8,1,1.25,1.5,99) for tp in(.5,.75,1,1.5,2,99) for T in(240,300,360,420,480,999)),reverse=True); print(*R[:10],sep='\n')
print('時間だけ',ex(99,99,360)[0]); print(*ex(*R[0][1:])[1],sep='\n')
