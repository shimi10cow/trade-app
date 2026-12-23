exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v1.py').read().split("for src in")[0])
C=[]
for name,a,b in WIN:
    last={1:-1e9,-1:-1e9}
    for t,v in MT:
        if not(a<=t<=b) or t-last[v]<8*60 or uview(t)!=v: continue
        i0,i1=MJ.searchsorted(t-4*60),MJ.searchsorted(t,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
        a4=A4[HJ.searchsorted(t,'right')-1]
        if any(-0.3*a4<=v*(x-p)<=0.3*a4 for p,_ in levels(v,t)): C.append((t,v)); last[v]=t
G=[]
for o in M:
    v=1 if o['type']=='pb' else -1; c=[x for x in C if x[1]==v]
    if not c: continue
    best=min(c,key=lambda x:abs(x[0]-o['t1'])); dt=(best[0]-o['t1'])/60
    j0,j1=MJ.searchsorted(o['t1'],'right')-1,MJ.searchsorted(best[0],'right')-1; a4=A4[HJ.searchsorted(o['t1'],'right')-1]
    G.append((dt,v*(Mc[j1]-Mc[j0])/a4))
G=np.array(G)
for h in (1,2,4,8,12,24):
    m=np.abs(G[:,0])<=h; print(f"±{h:>2} 時間以内: {m.sum():>2} 個  候補が後なら価格は平均 {np.mean(G[m&(G[:,0]>0),1]) if (m&(G[:,0]>0)).any() else 0:+.2f} ATR4 不利")
m=np.abs(G[:,0])<=12; print('±12 時間で拾えた印の時間差（候補−印、時間）:',sorted(np.round(G[m,0]).astype(int).tolist()))
D=[]
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    i0,i1=MJ.searchsorted(t-4*60),MJ.searchsorted(t+4*60); ex=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
    j=MJ.searchsorted(t,'right')-1
    D.append((v*(o['p1']-ex)/a4, v*(Mc[j]-ex)/a4))
D=np.array(D); print('印の価格は前後 4 時間の極値から 中央値',np.round(np.median(D[:,0]),2),'ATR4、印の足の終値は極値から',np.round(np.median(D[:,1]),2),'ATR4')
print('印の価格が極値から 0.2ATR4 以内:',(D[:,0]<=0.2).sum(),'/',len(D))
