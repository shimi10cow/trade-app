"""Where does your trend line actually touch price? (the end points you place are often not the touches)"""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tlval4.py').read().split("C=collections.Counter()")[0])
def vtf(o,JJ,i):  # line value at bar i of this TF (linear in this TF's bars)
    a=JJ.searchsorted(o['t1'],'right')-1; b=JJ.searchsorted(o['t2'],'right')-1; return o['p1']+(o['p2']-o['p1'])*(i-a)/max(1,b-a)
R=[]
for o in O:
    tf=o.get('tf') or 'H4'; JJ,Op,H,L,Cl,A,b=FR[tf]; T=o['rt']; i1=JJ.searchsorted(T,'right')-1
    a=JJ.searchsorted(min(o['t1'],o['t2']),'right')-1
    bq=JJ.searchsorted(max(o['t1'],o['t2']),'right')-1; sup=np.median([L[i]-vtf(o,JJ,i) for i in range(a,bq+1)])>np.median([vtf(o,JJ,i)-H[i] for i in range(a,bq+1)]); ext=L if sup else H; bod=np.minimum(Op,Cl) if sup else np.maximum(Op,Cl)
    i1=max(bq,min(i1,bq+30)); lo=max(0,a-20); idx=range(lo,i1+1)
    touch=[i for i in idx if abs(ext[i]-vtf(o,JJ,i))<=0.15*A[i]]
    cross=[i for i in range(a,bq+1) if (bod[i]<vtf(o,JJ,i)-0.05*A[i]) if sup] if sup else [i for i in range(a,i1+1) if bod[i]>vtf(o,JJ,i)+0.05*A[i]]
    wick=[i for i in range(a,bq+1) if (ext[i]<vtf(o,JJ,i)-0.15*A[i] if sup else ext[i]>vtf(o,JJ,i)+0.15*A[i])]
    k=-1 if sup else 1
    dp=[i for i in touch if any(r[1]==k and abs(r[2]-JJ[i])<=b*0 + (1 if True else 0) and r[4]<=T for r in DW[tf] if abs(r[2]-JJ[i])<=b)]
    R.append((tf,len(touch),len(dp),len(cross),len(wick),i1-a))
R=np.array([r[1:] for r in R]); tfs=[r for r in O]
print('線に触れている足（ヒゲ先 0.15ATR 以内）の数 中央値',np.median(R[:,0]),'／ 0 本',(R[:,0]==0).sum(),'1 本',(R[:,0]==1).sum(),'2 本',(R[:,0]==2).sum(),'3 本以上',(R[:,0]>=3).sum())
print('触れている足のうち、その時間足のダウの山谷',R[:,1].sum(),'/',R[:,0].sum())
print('2点のあいだで：線を実体で抜けている足がある線',(R[:,2]>0).sum(),'/',len(R),'、ヒゲで 0.15ATR 以上はみ出す足がある線',(R[:,3]>0).sum())
