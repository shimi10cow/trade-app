import sys,io,contextlib
z=sys.argv[1]
src=open('mh.py').read().split("import sys; R=[]")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
g=np.random.default_rng(3); T=[tg]+[{p:tg[p][q] for p in SG} for q in(g.permutation(10) for _ in range(12))]
TM=np.array([[t[p][ds.index(d)] for d,p in D] for t in T]); base=TM[0]; best=np.zeros(len(T),int)
import itertools
for e in((1020,1080) if z=='JST' else (540,600)):
  for x in range(e+60,e+960,60):
    for rel,sls,tps in((0,(0,20,30,40),(0,30,50,76)),(1,(0,.3,.5,1),(0,.5,.75,1))):
      for sl in sls:
        for tp in tps:
          val=[]
          for d,p in D:
            c,h,l,s=bars[z,d,p]; E=c[e]; adv=np.maximum(h,l)[e:x]-E; fav=E-np.minimum(h,l)[e:x]; k=atr[d,p] if rel else 1; S=sl*k if sl else 9e9; Q=tp*k if tp else 9e9
            a,b=adv>=S,fav>=Q; i=a.argmax() if a.any() else 10**9; j=b.argmax() if b.any() else 10**9
            val.append((-S if i<=j else Q) if min(i,j)<10**9 else E-c[x]); val[-1]-=SG[p][1]
          best=np.maximum(best,(np.abs(np.array(val)[None]-TM)<3).sum(1))
print('損切り/利確',z,'実',best[0],'でたらめ',best[1:])
