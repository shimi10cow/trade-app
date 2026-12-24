"""Recall against your 143 replay lines + how many auto lines are on show at once (a recall bought with many lines is no good)."""
import sys,json,numpy as np,pandas as pd,collections,datetime
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
from rvlib import server_to_jst_min
files=sys.argv[1:]; TOL=0.3
m=pd.read_pickle(f'{SP}/EURUSD_long_server.pkl'); X=m.resample('4h').agg({'h':'max','l':'min','c':'last'}).dropna()
J=np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index))); pc=X.c.shift(); A4=pd.concat([X.h-X.l,(X.h-pc).abs(),(X.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
fi=lambda t:J.searchsorted(t,'right')-1+((t-J[max(0,J.searchsorted(t,'right')-1)])/240)
def val(ta,pa,tb,pb,t): a,b,c=fi(ta),fi(tb),fi(t); return pa+(pb-pa)*(c-a)/max(1e-9,b-a)
AU=[]
for fn in files:
    for tf,R in json.load(open(fn)).items():
        AU+=[(tf,r) for r in R]
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type']=='t' and not o.get('del') and o.get('rt') and o.get('t2') and not o.get('src') and o.get('tf')!='M15' and max(o['t1'],o['t2'])<=o['rt']+1440 and o['rt']-max(o['t1'],o['t2'])<=90*1440]   # VALID: drawn in replay (12/24: lines stamped rt=2010-01-01 by mistake are out)
ok=collections.Counter(); n=collections.Counter(); alive=[]
for o in O:
    T=max(o['rt'],max(o['t1'],o['t2'])+60); a4=A4[J.searchsorted(T,'right')-1]; cand=[(tf,r) for tf,r in AU if r[0]<=T<r[1]]; alive.append(len(cand))
    hit=[tf for tf,r in cand if max(abs(val(r[2],r[3],r[4],r[5],o['t1'])-o['p1']),abs(val(r[2],r[3],r[4],r[5],o['t2'])-o['p2']))/a4<=TOL]
    n[o['tf']]+=1; ok[o['tf']]+=bool(hit); ok['同じ時間足']+=o['tf'] in hit
print(f"一致 {sum(ok[k] for k in ('D1','H4','H1'))}/{len(O)}（日足 {ok['D1']}/{n['D1']}・H4 {ok['H4']}/{n['H4']}・H1 {ok['H1']}/{n['H1']}、時間足も同じ {ok['同じ時間足']}）、その時に出ていた自動の線 平均 {np.mean(alive):.1f} 本")
