"""12/24 user: check the auto trend lines properly against every trend line you drew in replay (you saw only the past then).
Match = an auto line (propulsion or correction, any TF) shown at the moment you drew yours whose value is within TOL x ATR(H4) of yours
at both of your points. Also: same TF or not, and what the near misses are."""
import json,datetime,collections,numpy as np,pandas as pd,sys
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
TOL=float(sys.argv[1]) if len(sys.argv)>1 else 0.3
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X=m.resample('4h').agg({'h':'max','l':'min','c':'last'}).dropna()
J=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); pc=X.c.shift(); A4=pd.concat([X.h-X.l,(X.h-pc).abs(),(X.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
fi=lambda t:J.searchsorted(t,'right')-1+((t-J[max(0,J.searchsorted(t,'right')-1)])/240)   # H4 bar position (weekends not counted)
def val(ta,pa,tb,pb,t): a,b,c=fi(ta),fi(tb),fi(t); return pa+(pb-pa)*(c-a)/max(1e-9,b-a)
AU=[]
for nm in ('ptl','ctl'):
    D=json.load(open(f'{SP}/review/data/{nm}_EURUSD.json'))
    for tf,R in D.items():
        for r in R: AU.append((nm,tf,r))
AU.sort(key=lambda x:x[2][0]); AT=np.array([x[2][0] for x in AU])
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type']=='t' and not o.get('del') and o.get('rt') and o.get('t2')]
res=collections.Counter(); bytf=collections.defaultdict(collections.Counter); miss=[]
for o in O:
    T=o['rt']; a4=A4[J.searchsorted(T,'right')-1]
    if o.get('src') in('ptl','ctl'):
        k='取り込み・消した' if o.get('no') else ('取り込み・そのまま' if abs(o['p1']-o['p2'])>0 and True else '')
    cand=[x for x in AU[:AT.searchsorted(T,'right')] if x[2][0]<=T<x[2][1]]
    best=None
    for nm,tf,r in cand:
        d=max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4
        if best is None or d<best[0]: best=(d,nm,tf,r)
    src=o.get('src') or 'あなた'
    if src in('ptl','ctl'): grp='no' if o.get('no') else 'taken'
    else: grp='own'
    ok=best is not None and best[0]<=TOL
    res[(grp,ok)]+=1; bytf[o.get('tf')][(grp,ok)]+=1
    if grp=='own' and not ok: miss.append((o,best))
own=[o for o in O if not o.get('src')]
print(f"あなたが引いた線 {len(own)} 本（リプレイ中に引いたもの）：その時に出ていた自動の線と {TOL}ATR 以内で一致 {res[('own',True)]} 本")
for tf in ('D1','H4','H1','M15'): c=bytf[tf]; n=c[('own',True)]+c[('own',False)]; print(f'  {tf}: {c[("own",True)]}/{n}')
print('自動の線を取り込んだもの：',res[('taken',True)]+res[('taken',False)],'本、消したもの：',res[('no',True)]+res[('no',False)],'本')
# near misses
dd=np.array([b[0] if b else 99 for o,b in miss]); print('一致しなかった線の、一番近い自動の線との差（ATR）：0.5 以内',(dd<=0.5).sum(),'、1 以内',(dd<=1).sum(),'、1 より大きい・自動の線なし',(dd>1).sum())
json.dump([dict(id=o['id'],tf=o.get('tf'),t1=o['t1'],p1=o['p1'],t2=o['t2'],p2=o['p2'],rt=o['rt'],d=(b[0] if b else None),near=(b[1:3]+(b[3][:6],) if b else None)) for o,b in miss],open(f'{SP}/long20/tlval_miss.json','w'),default=float)
