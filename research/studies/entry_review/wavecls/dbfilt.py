# 12/27 (user: 「今候補に上がってるやつで弾くもんがないかチェックする。また上げていい」): the relaxed W (results/wide_dbr/db.json) that pass the
#  candidate shape rules (谷の間 >= 8 H4 bars, the neck made by >= 2 H4 bars within 0.3 ATR of it), with the other shape numbers. Run inside cand_v7's set-up.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import numpy as np
D=json.load(open('results/wide_dbr/db.json')); out=[]
for x in D:
    v=x['v']; hh,ll,cc=(Hh,Hl,Hc) if v>0 else (-Hl,-Hh,-Hc)
    ka,kb=HJ.searchsorted(x['ta']),HJ.searchsorted(x['tb']); A=A4[kb]; seg=hh[ka:kb+1]; kn=ka+int(np.argmax(seg)); neck=seg.max()
    bn=int((seg>=neck-0.3*A).sum()); wn=(neck-max(cc[kn],cc[kn-1]))/A
    k=kb+1
    while k<len(cc) and cc[k]<=neck and k<kb+40: k+=1
    out.append(dict(x,w=int(kb-ka),bn=bn,pos=round((kn-ka)/max(1,kb-ka),2),wn=round(float(wn),2),brk=int(k-kb),ok=bool(kb-ka>=8 and bn>=2)))
json.dump(out,open('results/wide_dbr/db_shape_all.json','w'),default=float); print(len(out),sum(x['ok'] for x in out))
