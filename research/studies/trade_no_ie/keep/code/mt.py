import io,contextlib,sys
src=open('mh.py').read().split("import sys; R=[]")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
mode=sys.argv[1]
T0=np.array([tg[p][ds.index(d)] for d,p in D]); z='LDN'
if mode=='show':
    for e in(540,):
        print('入LDN9:00 各時刻に出た場合の損益(p)'); print('            実際 ',*[f'{x/60:>5g}' for x in range(570,1021,30)])
        for (d,p),a in zip(D,T0):
            c,h,l,s=bars[z,d,p]; E=c[e]; print(d,p,f'{a:6.1f}|',*[f'{E-c[x]-SG[p][1]:5.0f}' for x in range(570,1021,30)],'| 最大含み益',round((E-np.minimum(h,l)[e:1020]).max()),'最大含み損',round((np.maximum(h,l)[e:1020]-E).max()),'ATR',round(atr[d,p]))
else:
    z=mode; g=np.random.default_rng(3); T=[tg]+[{p:tg[p][q] for p in SG} for q in(g.permutation(10) for _ in range(30))]
    TM=np.array([[t[p][ds.index(d)] for d,p in D] for t in T]); best=np.zeros(len(T),int); top=[]
    for e in(range(1020,1081,30) if z=='JST' else range(540,601,30)):
      for x in range(e+60,e+721,30):
        pre=[]
        for d,p in D:
            c,h,l,s=bars[z,d,p]; E=c[e]; pre.append((np.maximum.accumulate(np.maximum(h,l)[e:x])-E,np.maximum.accumulate(E-np.minimum(h,l)[e:x]),E-c[x],atr[d,p],SG[p][1]))
        for rel,sls,tps in((0,(0,20,30,40),(0,25,30,40,50,76)),(1,(0,.3,.5,.75),(0,.4,.5,.6,.75,1))):
          for sl in sls:
            for tp in tps:
              val=[]
              for A_,F_,end,k0,sp in pre:
                k=k0 if rel else 1; S=sl*k if sl else 9e9; Q=tp*k if tp else 9e9; i=np.searchsorted(A_,S); j=np.searchsorted(F_,Q); n=len(A_)
                val.append((end if min(i,j)>=n else -S if i<=j else Q)-sp)
              r=(np.abs(np.array(val)[None]-TM)<3).sum(1); best=np.maximum(best,r); top.append((int(r[0]),z,e/60,x/60,rel,sl,tp))
    top.sort(reverse=True); print(z,'実',best[0],'でたらめ',np.bincount(best[1:]),'(0件〜の回数)',top[:5])
