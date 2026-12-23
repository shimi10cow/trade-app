import sys,json,numpy as np,pandas as pd,datetime
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/ptleval.py').read().split("for tf in TFS:")[0].replace("PT=json.load(open(sys.argv[1])); TFS=sys.argv[2].split(',')","PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))"))
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
rows=[]
for u in O:
    if u['type']!='t' or u.get('tf')!='H4': continue
    (t1,p1),(t2,p2)=sorted([(u['t1'],u['p1']),(u['t2'],u['p2'])]); side=1 if p2>p1 else -1; rt=max(u.get('rt') or t2,t2)
    if uview(rt)!=side: continue
    a=a4(t2); tol=0.3*a
    match=any(r[6]==side and r[2]<=t2+1440 and abs(val(r,t1)-p1)<=tol and abs(val(r,t2)-p2)<=tol for r in PT['H4'])
    i0,i1=HJ.searchsorted(t1),HJ.searchsorted(rt,'right')
    lv=p1+(p2-p1)/(t2-t1)*(HJ[i0:i1]-240-t1)
    ex=(Hl[i0:i1] if side>0 else Hh[i0:i1]); pierce=(side*(lv-ex)).max()/a     # deepest wick through the line before it was drawn
    cl=(side*(lv-Hc[i0:i1])).max()/a
    P=[r for r in DW['H4']['piv'] if r[1]==-side]
    isp=lambda t,p:any(abs(r[2]-t)<=480 and abs(r[3]-p)<=0.15*a for r in P)
    i2=HJ.searchsorted(t2); nh=(Hh if side>0 else -Hl)[i2:i1].max(initial=-9); ph=(Hh if side>0 else -Hl)[i0:i2].max(initial=-9)
    rows.append(dict(when=f(t1),match=match,ヒゲ刺さり=round(pierce,2),終値で下=round(cl,2),点1が山谷=isp(t1,p1),点2が山谷=isp(t2,p2),
                     新高値=round(((nh-ph)/a) if side>0 else ((nh-ph)/a),2),日数=round((t2-t1)/1440,1)))
X=pd.DataFrame(rows); print(X.groupby('match')[['ヒゲ刺さり','終値で下','新高値','日数']].median()); print(X.groupby('match')[['点1が山谷','点2が山谷']].mean().round(2))
print(X[~X.match].to_string(index=False))
