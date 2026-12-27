"""Why the user goes to 'wait': H4 Dow flip / H4 line break / H1 line break, and why an H4 line break often does NOT lead to wait
(still in the H4 fort buy area, D1 still has room)."""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
P2=json.load(open(f'{SP}/long20/ptl_H4_1.0_0.json'))
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
def flip_against(v,t,back):
    T=SK['H4']; S=DW['H4']['st']; return any(t-back<S[k][0]<=t and S[k][1]==-v for k in range(T.searchsorted(t-back),T.searchsorted(t,'right')))
def h4brk(v,t,back): return [r for r in P2['H4'] if r[7] and r[6]==v and t-back<r[7]<=t]
def h1brk(v,t,back): return any(r[7] and r[6]==v and t-back<r[7]<=t for r in PT['H1'])
def fortdist(v,t):
    S=st('H4',t); j=MJ.searchsorted(t,'right')-1
    if S[1]!=v or S[2] is None: return np.nan
    return round(v*(Mc[j]-S[2])/a4(t),1)
rows=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,_) in enumerate(E):
        if v==0 and k and E[k-1][1]!=0:
            pv=E[k-1][1]; e=env(pv,t)
            rows.append(dict(when=f(t),前=('買' if pv>0 else '売'),H4ダウ転換3日=flip_against(pv,t,3*1440),H4推進TL割れ5日=bool(h4brk(pv,t,5*1440)),H1推進TL割れ2日=h1brk(pv,t,2*1440),
                             砦まで=fortdist(pv,t),日足同じ=st('D1',t)[1]==pv,日足更新=e['d1waves'],加熱=e['heat']))
W=pd.DataFrame(rows); print(W.to_string(index=False))
print('どれか（H4ダウ転換・H4推進TL割れ・H1推進TL割れ）:',(W.H4ダウ転換3日|W.H4推進TL割れ5日|W.H1推進TL割れ2日).sum(),'/',len(W))
# H4 line breaks while the user kept the view: fort distance and D1
print('\n■ H4 推進TL が割れた時（目線と同じ向きの線）：その後 3 日以内に様子見・反対にしたか')
R=[]
for name,a,b in WIN:
    for r in P2['H4']:
        if not r[7] or not(a<=r[7]<=b): continue
        v=r[6]; t=r[7]; u=uview(t)
        if u!=v: continue
        nx=[e for e in EV if t<e[0]<=t+3*1440]
        R.append(dict(when=f(t),変えた=bool(nx and nx[0][1]!=v),砦まで=fortdist(v,t),日足同じ=st('D1',t)[1]==v,日足更新=env(v,t)['d1waves']))
X=pd.DataFrame(R); print(X.to_string(index=False)); print(X.groupby('変えた')[['砦まで','日足同じ','日足更新']].mean().round(2))
