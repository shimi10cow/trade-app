exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v1.py').read().split("for src in")[0])
R=[]
print('窓の外の印',sum(not any(a<=o['t1']<=b for _,a,b in WIN) for o in M))
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    i0,i1=MJ.searchsorted(t-8*60),MJ.searchsorted(t+60,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
    L=levels(v,t); d=min([abs(x-p)/a4 for p,_ in L],default=9)
    mt=[tt for tt,vv in MT if vv==v and t-12*60<=tt<=t+12*60]
    R.append(dict(目線=uview(t)==v,v1=(at(V1[[n for n,a,b in WIN if a<=t<=b][0]],t)==v) if any(a<=t<=b for _,a,b in WIN) else None,H4ダウ=h4tr(t)==v,線まで=round(d,2),M15転換=bool(mt)))
X=pd.DataFrame(R)
print('あなたの目線と同じ向き',X.目線.sum(),'/ v1 と同じ',X.v1.sum(),'/ H4 ダウと同じ',X.H4ダウ.sum(),'（60 個中）')
print('近くの線まで（ATR4）:',pd.cut(X.線まで,[-1,0.3,0.6,1.0,2,99]).value_counts(sort=False).to_dict())
print('前後 12 時間に M15 ダウ転換あり',X.M15転換.sum())
