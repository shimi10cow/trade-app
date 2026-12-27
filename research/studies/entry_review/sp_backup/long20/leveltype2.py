"""Level types as the user defines them (12/23):
 砦 = the current 押し安値/戻り高値 of the trend; 出入口 = a PAST 押し安値/戻り高値 (a protected level of an earlier Dow trend);
 ネックライン = neckline of a double bottom/top (higher low then the middle high broken, same TF);
 前の高値（リターンムーブ）= the trend's previous high broken clearly, then price comes back to it.
 TF priority: D1, H4, then H1 (H1 only counts when no D1/H4 level is there)."""
import json,glob,sys,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/envtype.py').read().split("TFM={")[0])
HC={}
def closes(tf):
    if tf not in HC:
        rule={'H1':'1h','H4':'4h','D1':'1D'}[tf]; mins={'H1':60,'H4':240,'D1':1440}[tf]; J,h,l,c,_=bars(rule,mins); HC[tf]=(J,c)
    return HC[tf]
def broke(tf,p,s,t0,t1,by):
    J,c=closes(tf); i0=J.searchsorted(t0,'right'); i1=J.searchsorted(t1,'right'); return bool((s*(c[i0:i1]-p)>by).any())
LOOK={'D1':720,'H4':180,'H1':30}
def kinds(tf,s,t):
    a=a4(t); x=ext(s,t,8); band=(0.5 if tf=='D1' else 0.3)*a; near=lambda p:p is not None and abs(p-x)<=band
    out=[]; S=st(tf,t)
    if S[1]==s and near(S[2]): out.append('砦')
    Q=DW[tf]['st'][:SK[tf].searchsorted(t,'right')]
    past={Q[k-1][2] for k in range(1,len(Q)) if Q[k][0]>=t-LOOK[tf]*1440 and Q[k][1]!=Q[k-1][1] and Q[k-1][1]!=0 and Q[k-1][2] is not None}   # forts that were broken (trend changed)
    if any(near(p) for p in past): out.append('出入口')
    P=piv(tf,t,t-LOOK[tf]*1440)
    for k in range(len(P)-2):
        l1,h,l2=P[k],P[k+1],P[k+2]
        if l1[1]==-s and h[1]==s and l2[1]==-s and s*(l2[3]-l1[3])>0 and near(h[3]) and broke(tf,h[3],s,l2[2],t,0): out.append('ネックライン'); break
    for r in P:
        if r[1]==s and near(r[3]) and broke(tf,r[3],s,r[2],t,1.0*a): out.append('前の高値（リターンムーブ）'); break
    if tf in('D1',) and not out and any(near(r[3]) for r in P): out.append('水平線')
    return out
ORDER=['砦','出入口','ネックライン','前の高値（リターンムーブ）','水平線']
def classify(s,t):
    allk={tf:kinds(tf,s,t) for tf in ('D1','H4','H1')}
    for tf in ('D1','H4','H1'):
        for k in ORDER:
            if k in allk[tf]: return f'{tf} {k}', '; '.join(f"{tf}:{'/'.join(v)}" for tf,v in allk.items() if v)
    return 'なし', ''
if __name__=='__main__':
    E=pd.read_json(f'{SP}/long20/envtype.json')
    res=[classify(s,t) for s,t in zip(E.s,E.t)]
    E['lt2']=[r[0] for r in res]; E['lt2all']=[r[1] for r in res]
    E.to_json(f'{SP}/long20/envtype2.json',orient='records',force_ascii=False); print('ok')
