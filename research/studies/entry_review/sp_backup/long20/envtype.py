"""Redesign step 1: classify every entry (user marks + auto candidates) by (a) what level it has at its back and (b) the D1/W environment,
then show results per class. Levels are bands of +-BAND*ATR4 around Dow pivots."""
import json,glob,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'; sys.path.insert(0,SP)
SYM=__import__('os').environ.get('SYM','EURUSD')   # 12/30 通貨（初期 EURUSD）
from rvlib import server_to_jst_min
BAND=0.3
m=pd.read_pickle(f'{SP}/{SYM}_long_server.pkl'); agg={'o':'first','h':'max','l':'min','c':'last'}
def bars(rule,mins):
    X=m.resample(rule).agg(agg).dropna(); J=server_to_jst_min(pd.DatetimeIndex(X.index))+mins
    tr=np.maximum(X.h-X.l,np.maximum(abs(X.h-X.c.shift()),abs(X.l-X.c.shift()))); return J,X.h.values,X.l.values,X.c.values,tr.rolling(14).mean().values
MJ,Mh,Ml,Mc,_=bars('15min',15); HJ,Hh,Hl,Hc,A4=bars('4h',240); DJ,Dh,Dl,Dc,AD=bars('1D',1440)
DW={tf:json.load(open(f'{SP}/review/data/dow_{SYM}_{tf}.json')) for tf in ('M15','H1','H4','D1')}
PK={tf:np.array([r[4] for r in DW[tf]['piv']]) for tf in DW}; SK={tf:np.array([r[0] for r in DW[tf]['st']]) for tf in DW}
def st(tf,t): i=SK[tf].searchsorted(t,'right')-1; return DW[tf]['st'][i] if i>=0 else [0,0,None,None]
def piv(tf,t,since): P=DW[tf]['piv'][:PK[tf].searchsorted(t,'right')]; return [r for r in P if r[2]>=since]
def a4(t): return A4[HJ.searchsorted(t,'right')-1]
def ext(s,t,h=4):
    i0=MJ.searchsorted(t-h*60); i1=MJ.searchsorted(t,'right'); return (Ml[i0:i1].min() if s>0 else Mh[i0:i1].max())
def outcome(s,t,days=10):
    a=a4(t); j=MJ.searchsorted(t,'right')-1; e=Mc[j]; sl=ext(s,t)-s*0.2*a; R=s*(e-sl)
    if R<=0: return np.nan
    k=MJ.searchsorted(t+days*1440); adv=(Ml if s>0 else Mh)[j+1:k]; fav=(Mh if s>0 else Ml)[j+1:k]
    hs=np.nonzero(s*(adv-sl)<=0)[0]; iS=hs[0] if len(hs) else len(adv); h=np.nonzero(s*(fav-e)>=3*R)[0]
    return 1.0 if len(h) and h[0]<iS else 0.0
def level_type(s,t):
    a=a4(t); x=ext(s,t,8); near=lambda p:abs(p-x)<=BAND*a
    S4=st('H4',t); P4=piv('H4',t,t-180*1440)
    if S4[1]==s and S4[2] is not None and near(S4[2]): return 'H4 砦'
    if S4[1]==-s and S4[2] is not None and near(S4[2]): return 'H4 砦（逆の戻り高値を抜けた後）'
    for r in P4[::-1]:
        if r[1]==s and near(r[3]): return 'H4 出入口（前の高値が支え）'
    for r in P4[::-1]:
        if r[1]==-s and near(r[3]): return 'H4 前の安値'
    for r in piv('H1',t,t-72*60)[::-1]+piv('M15',t,t-72*60)[::-1]:
        if r[1]==-s and near(r[3]) and r[2]<t-6*60: return 'ダブル（H1/M15 の安値が並ぶ）'
    if st('H1',t)[1]==s: return 'H1 トレンド中（線なし）'
    return 'その他'
def env(s,t):
    i=DJ.searchsorted(t,'right')-1; S=st('D1',t); tr=S[1]; rel=tr*s
    k=SK['D1'].searchsorted(t,'right')-1
    while k>0 and DW['D1']['st'][k-1][1]==tr: k-=1
    t0=DW['D1']['st'][k][0] if k>=0 else t; waves=sum(1 for r in piv('D1',t,t0-1) if r[1]==tr)
    k2=k-1; 
    while k2>0 and DW['D1']['st'][k2-1][1]==-tr: k2-=1
    prev=(t0-DW['D1']['st'][k2][0])/1440 if k2>=0 else np.nan
    heat=s*(Dc[i]-Dc[max(0,i-20)])/AD[i]
    w=slice(max(0,i-260),i+1); hi,lo=Dh[w].max(),Dl[w].min(); pos=(Dc[i]-lo)/(hi-lo); pos=pos if s>0 else 1-pos
    side=(i-(np.argmax(Dh[max(0,i-60):i+1]) if s>0 else np.argmin(Dl[max(0,i-60):i+1]))-max(0,i-60))
    side=i-max(0,i-60)-(np.argmax(Dh[max(0,i-60):i+1]) if s>0 else np.argmin(Dl[max(0,i-60):i+1]))
    if rel<0: cls='日足 逆向き'
    elif rel==0: cls='日足 なし'
    else: cls='日足 同じ・初動（更新 0〜1）' if waves<=1 else ('日足 同じ・中盤（2〜3）' if waves<=3 else '日足 同じ・終盤（4 以上）')
    return dict(d1rel=rel,d1waves=waves,d1prev=round(prev,0),heat=round(heat,2),pos52=round(pos,2),side=int(side),env=cls)
TFM={'M15':15,'H1':60,'H4':240}
rows=[]
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type'] in('pb','ps') and not o.get('del')]
for o in O:
    s=1 if o['type']=='pb' else -1; t=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    rows.append(dict(src='▲▼',year=int(pd.Timestamp(t*60,unit='s').year),s=s,t=t,why=','.join(o.get('why') or []),lag=(o.get('rt',t)-o['t1'])/1440,r3=outcome(s,t),lt=level_type(s,t),**env(s,t)))
for f in sorted(glob.glob(f'{SP}/long20/f6_20*.json')):
    y=int(f[-9:-5])
    for c in json.load(open(f)):
        if c.get('R_atr') is None: continue
        rows.append(dict(src='自動',year=y,s=c['s'],t=c['t'],r3=c['r3'],drops=c.get('drops'),wide=c.get('wide'),lt=level_type(c['s'],c['t']),**env(c['s'],c['t'])))
pd.DataFrame(rows).to_json(f'{SP}/long20/envtype.json',orient='records',force_ascii=False); print(len(rows))
