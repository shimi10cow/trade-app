# 12/27 (user: 「谷の見え方を考える」): ways to measure 「谷（山）が谷に見えない」 on the judged double bottoms (results/db_shape.json), H4, buy terms.
#  Run inside cand_v7's set-up. Out: results/db_valley.json
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import numpy as np
P={}
for f in ('db_pick','db_pick50'):
    for pk in json.load(open(f'results/{f}.json')): P[(pk['te'],pk['v'])]=pk
I=json.load(open('results/chk_db_20261227.json'))+json.load(open('results/chk_db50_20261227.json'))
pk_of={it['id']:pk for it,pk in zip(I,json.load(open('results/db_pick.json'))+json.load(open('results/db_pick50.json')))}
X=json.load(open('results/db_shape.json')); out=[]
for x in X:
    pk=pk_of[x['id']]; v=pk['v']; hh,ll,cc=(Hh,Hl,Hc) if v>0 else (-Hl,-Hh,-Hc)
    ka,kb=HJ.searchsorted(pk['ta']),HJ.searchsorted(pk['tb']); A=A4[kb]; seg=hh[ka:kb+1]; kn=ka+int(np.argmax(seg)); neck=seg.max(); p1,p2=ll[ka],ll[kb]
    # 1) H4 swings (pivots) between the two lows: a clean W has one high and no other low
    Pv=[r for r in P4 if pk['ta']<r[2]<pk['tb']]; nh=sum(r[1]==v for r in Pv); nl=sum(r[1]==-v for r in Pv)
    # 2) how wiggly: path of closes from low 1 to low 2 / (2 x neck height)  (straight up and down = 1)
    path=np.abs(np.diff(cc[ka:kb+1])).sum()/max(1e-9,(neck-p1)+(neck-p2))
    # 3) each valley seen from both sides: the left side of valley 2 (neck - p2) and its right side (the highest high from low 2 to the neck break), vs the valley's own width
    k=kb+1
    while k<len(cc) and cc[k]<=neck and k<kb+40: k+=1
    # 4) bars making the bottom: bars with a low within 0.3 ATR of each low (a valley of several bars, not one wick)
    b1=int((ll[max(0,ka-6):kn+1]<=p1+0.3*A).sum()); b2=int((ll[kn:min(len(ll),kb+7)]<=p2+0.3*A).sum())
    # 5) the neck as a peak: bars with a high within 0.3 ATR of the neck, and how far price fell back each side of it within 3 bars
    bn=int((hh[ka:kb+1]>=neck-0.3*A).sum())
    # 6) the deepest dip inside the W that is not one of the two lows (a 3rd valley) / neck height
    mid=ll[ka+1:kb]; third=0.0
    if len(mid):
        jj=[j for j in range(ka+2,kb-1) if ll[j]<=ll[j-1] and ll[j]<=ll[j+1] and abs(j-ka)>2 and abs(kb-j)>2]
        third=max([(neck-ll[j])/(neck-max(p1,p2)) for j in jj]+[0.0])
    out.append(dict(x,nh=nh,nl=nl,path=round(float(path),2),b1=b1,b2=b2,bn=bn,third=round(float(third),2)))
json.dump(out,open('results/db_valley.json','w'),ensure_ascii=False,default=float); print(len(out))
