"""Step 1 of the reset: the user's view (目線 marks tu/td/tn) as a timeline vs the auto H4 / D1 Dow, and the context at each switch.
No R figures. Double bottom/top = the agreed dsc.py definition."""
import json,sys,datetime,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/envtype.py').read().split("TFM={")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
O=[o for o in (json.load(open(f'{SP}/db10/all.json'))['objs'] if SYM=='EURUSD' else []) if not o.get('del')]
EV=sorted([(o['t1']+{'H4':240,'H1':60}.get(o.get('tf'),240),{'tu':1,'td':-1,'tn':0}[o['type']],o.get('tf')) for o in O if o['type'] in('tu','td','tn')])
WIN=[('2003-04',17660000,17990000),('2010',21030000,21440000),('2018',25220000,25445000)]
PT=json.load(open(f'{SP}/review/data/ptl_{SYM}.json'))
P4=DW['H4']['piv']
def dbl(v,t,back=3*1440):
    """agreed definition: two H4 lows within 2 ATR, 6..60 H4 bars apart, neck >= 1 ATR above the higher low, first H4 close beyond the neck
    within 30 bars of the 2nd low. returns the neck break time if it happened in (t-back, t]"""
    L=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-v and r[2]>=t-90*1440]
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            a,b=L[i],L[j]; ka,kb=HJ.searchsorted(a[2]),HJ.searchsorted(b[2]); A=A4[kb]
            if not(6<=kb-ka<=60) or abs(a[3]-b[3])>2*A: continue
            seg=(Hh if v>0 else Hl)[ka:kb+1]; neck=seg.max() if v>0 else seg.min()
            if v*(neck-(max(a[3],b[3]) if v>0 else min(a[3],b[3])))<1*A: continue
            for k in range(kb+1,min(kb+31,len(Hc))):
                if v*(Hc[k]-neck)>0:
                    if t-back<HJ[k]<=t: return f"{'ダブルボトム' if v>0 else 'ダブルトップ'}（ネック抜け {f(HJ[k])[3:]}{'・切り上げ' if v*(b[3]-a[3])>=0 else ''}）"
                    break
    return ''
def ptl_broken(v,t,tf,back=3*1440):
    return any(r[7] and r[6]==-v and t-back<r[7]<=t for r in PT[tf])
def h4waves(t):
    S=st('H4',t); tr=S[1]; k=SK['H4'].searchsorted(t,'right')-1
    while k>0 and DW['H4']['st'][k-1][1]==tr: k-=1
    t0=DW['H4']['st'][k][0]; return tr,sum(1 for r in piv('H4',t,t0-1) if r[1]==tr),round((t-t0)/1440,1)
def since_same(tf,v,t):
    """days the auto trend has already been v (+) or days until it becomes v (-)"""
    T=SK[tf]; S=DW[tf]['st']; i=T.searchsorted(t,'right')-1
    if S[i][1]==v:
        k=i
        while k>0 and S[k-1][1]==v: k-=1
        return round((t-S[k][0])/1440,1)
    for k in range(i+1,len(S)):
        if S[k][1]==v: return -round((S[k][0]-t)/1440,1)
    return np.nan
rows=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,tf) in enumerate(E):
        prev=E[k-1][1] if k else None
        e=env(1 if v>=0 else -1,t); tr4,w4,age4=h4waves(t); d1=st('D1',t)[1]
        r=dict(win=name,when=f(t),tf=tf,prev={1:'買',-1:'売',0:'様子見',None:'-'}[prev],view={1:'買',-1:'売',0:'様子見'}[v],
               autoH4={1:'買',-1:'売',0:'-'}[tr4],h4waves=w4,h4age=age4,autoD1={1:'買',-1:'売',0:'-'}[d1],d1waves=e['d1waves'],heat=e['heat'],side=e['side'],d1prev=e['d1prev'])
        if v!=0:
            r['H4まで']=since_same('H4',v,t); r['D1まで']=since_same('D1',v,t)
            r['形']=dbl(v,t); r['H4推進TL逆抜け']=ptl_broken(v,t,'H4'); r['D1推進TL逆抜け']=ptl_broken(v,t,'D1',10*1440)
        rows.append(r)
    # time agreement
    ts=np.arange(a,b,240); uv=[]; 
    for t in ts:
        p=[e for e in E if e[0]<=t]; uv.append(p[-1][1] if p else np.nan)
    uv=np.array(uv); m=~np.isnan(uv)&(uv!=0)
    h4=np.array([st('H4',t)[1] for t in ts]); d1=np.array([st('D1',t)[1] for t in ts])
    print(f"{name}: 目線あり {m.mean()*100:.0f}%（様子見 {(uv==0).mean()*100:.0f}%）｜ 目線ありの時、自動H4と同じ {(h4[m]==uv[m]).mean()*100:.0f}%・自動日足と同じ {(d1[m]==uv[m]).mean()*100:.0f}%・両方同じ {((h4[m]==uv[m])&(d1[m]==uv[m])).mean()*100:.0f}%")
R=pd.DataFrame(rows); R.to_json(f'{SP}/long20/viewline.json',orient='records',force_ascii=False)
pd.set_option('display.width',250); print(R.to_string(index=False))
