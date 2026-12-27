# 12/27 the 砦 price of each EURUSD-TR item as the wide run saw it (hz_new under the wide env), and the H4 high whose break made it.
import os, json
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
E={(e['te'],e['v']):e for e in json.load(open('results/wide_dbw/wide.json'))}; out={}
for pk in json.load(open('results/tri_pick.json')):
    e=E[(pk['te'],pk['v'])]; v=e['v']; t=e['t0']; j=HJ.searchsorted(t,'right')-1
    L=[p for p,k in hz_new(v,t) if k=='砦']
    H=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==v and r[2]>=t-120*1440]
    hi=None
    for r in H[::-1]:
        k0=HJ.searchsorted(r[2],'right'); br=[k for k in range(k0,j+1) if v*(Hc[k]-r[3])>0]
        if br: hi=(int(r[2]),float(r[3]),int(HJ[br[0]])); break
    out[str(pk['te'])]=dict(tori=L[0] if L else None,hi=hi)
json.dump(out,open('results/tri_lines.json','w')); print(out)
