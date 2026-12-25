"""12/25 spot check #2: a lower-TF line that is the same line as a higher-TF one (both points within one higher-TF bar) is not shown on the lower TF.
argv: in_pattern out_pattern ('{}' = ptl/ctl)"""
import json,sys
UP={'M15':('H1',60),'H1':('H4',240),'H4':('D1',1440)}
D={nm:json.load(open(sys.argv[1].format(nm))) for nm in ('ptl','ctl')}
for tf,(hi,w) in UP.items():
    H=[r for nm in D for r in D[nm].get(hi,[])]; H.sort(key=lambda r:r[2]); import bisect; K=[r[2] for r in H]
    for nm in D:
        R=D[nm].get(tf,[]); keep=[]
        for r in R:
            i=bisect.bisect_left(K,r[2]-w); dup=False
            while i<len(H) and H[i][2]<=r[2]+w:
                q=H[i]; i+=1
                if (q[5]-q[3])*(r[5]-r[3])>0 and abs(q[4]-r[4])<=2*w and abs(q[2]-r[2])<=w: dup=True; break
            if not dup: keep.append(r)
        print(tf,nm,len(R),'→',len(keep)); D[nm][tf]=keep
for nm in D: json.dump(D[nm],open(sys.argv[2].format(nm),'w'))
