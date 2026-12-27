"""Where are the user's 60 marks lost now (v3 trigger, user view, page auto lines)?"""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v5.py').read().split("\nyrs=sum(")[0])
import collections
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
C=collections.Counter(); ex=collections.defaultdict(list)
for o in M:
    s=1 if o['type']=='pb' else -1; t=o['t1']; why=o.get('why') or []
    m=[e for e in E if e['v']==s and e['t0']-4*60<=o['t1']<=e['te']+8*60]
    if uview(t-1)!=s: k='1 目線が逆・様子見'
    elif not m: k='2 エリア（線・砦・前の高値）に触れていない'
    elif all(e['trig'] in('失敗','時間切れ') for e in m): k='3 エリアには来たが M15 のきっかけなし（'+m[0]['trig']+'）'
    elif not any(ct_ok(e['v'],e['te'],'H4') and ct_ok(e['v'],e['te'],'H1') for e in m if e['trig'] not in('失敗','時間切れ')): k='4 調整TL が割れていないので外した'
    else: k='5 拾えた'
    C[k]+=1; ex[k].append('・'.join(why[:3]))
for k in sorted(C): print(k,C[k],collections.Counter(w for x in ex[k] for w in x.split('・')).most_common(4))
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))
BJ={}
for tf,rule in (('H1','1h'),('H4','4h'),('D1','1D')):
    X=m.resample(rule).agg({'h':'max'}).dropna() if False else None
import numpy as np
def tl_d(o,tfs):
    s=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]; best=9
    for tf in tfs:
        for r in PT[tf]:
            if r[0]<=t<r[1] and r[6]==s:
                lv=r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2]); best=min(best,abs(o['p1']-lv)/a4)
    return best
def hz_d(o):
    s=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    P=[r for tf in ('H4','D1') for r in DW[tf]['piv'] if t-90*1440<=r[2] and r[4]<=t-4*60]
    return min([abs(o['p1']-r[3])/a4 for r in P] or [9])
lost=[o for o in M if uview(o['t1']-1)==(1 if o['type']=='pb' else -1) and not [e for e in E if e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60]]
for nm,fn in (('自動の推進TL（H4）',lambda o:tl_d(o,['H4'])),('自動の推進TL（日足・H4・H1）',lambda o:tl_d(o,['D1','H4','H1'])),('H4・日足の前の山谷の値段（水平線の代わり）',hz_d)):
    d=np.array([fn(o) for o in lost]); print(nm,'：落ちた',len(lost),'個のうち 0.3ATR 以内',(d<=0.3).sum(),'、0.5ATR 以内',(d<=0.5).sum(),'、1ATR 以内',(d<=1).sum())
rng=np.random.default_rng(0); R=[]
for name,a,b in WIN:
    for t in rng.integers(a,b,60):
        i=MJ.searchsorted(t)-1
        R.append(dict(type='pb',t1=int(MJ[i]),p1=float(Mc[i])))
d=np.array([hz_d(o) for o in R]); print('くらべ：でたらめな時刻の終値',len(R),'個のうち 0.3ATR 以内',f'{(d<=0.3).mean():.0%}','、0.5ATR 以内',f'{(d<=0.5).mean():.0%}')
