import pandas as pd,numpy as np
R=pd.read_json('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/envtype.json'); R=R[R.r3.notna()]
ev=lambda X:(X.r3*3-(1-X.r3)).mean()
U=R[R.src=='▲▼']; A=R[R.src=='自動'].copy(); A['P']=np.where(A.year<2016,'前','新')
def tab(col):
    out=[]
    for k in sorted(set(R[col])):
        u=U[U[col]==k]; a=A[(A[col]==k)&(A.P=='前')]; b=A[(A[col]==k)&(A.P=='新')]
        f=lambda X:f"{len(X):3}回 {ev(X):+.2f}R" if len(X) else '   -'
        out.append(f"{k:28s} ▲▼ {f(u)}（置くまで半日以内 {f(u[u.lag<=0.5])}） | 自動 前 {f(a)} | 新 {f(b)}")
    print('\n'.join(out))
print('■ 背にしている所の種類'); tab('lt')
print('\n■ 日足の環境'); tab('env')
print('\n■ 日足の加熱（20 日の動き／日足ATR）')
for lo,hi in ((-99,0),(0,3),(3,6),(6,99)):
    u=U[U.heat.between(lo,hi,inclusive='left')]; a=A[A.heat.between(lo,hi,inclusive='left')]
    print(f"  {lo}〜{hi}: ▲▼ {len(u)}回 {ev(u):+.2f}R | 自動 前 {len(a[a.P=='前'])}回 {ev(a[a.P=='前']):+.2f}R 新 {len(a[a.P=='新'])}回 {ev(a[a.P=='新']):+.2f}R")
print('\n■ 1 年の中の位置（入る向きで 0=安値側 1=高値側）')
for lo,hi in ((0,.33),(.33,.67),(.67,1.01)):
    u=U[U.pos52.between(lo,hi,inclusive='left')]; a=A[A.pos52.between(lo,hi,inclusive='left')]
    print(f"  {lo}〜{hi}: ▲▼ {len(u)}回 {ev(u):+.2f}R | 自動 前 {len(a[a.P=='前'])}回 {ev(a[a.P=='前']):+.2f}R 新 {len(a[a.P=='新'])}回 {ev(a[a.P=='新']):+.2f}R")
print('\n■ ▲▼ の分け方（日足の環境 × 背にしている所）'); print(pd.crosstab(U.env,U.lt))
print('\n■ 自動：日足の環境 × 種類（前／新 の R、10 回以上だけ）')
g=A.groupby(['env','lt','P']).apply(lambda X:pd.Series(dict(n=len(X),ev=round(ev(X),2)))).unstack('P')
g=g[(g[('n','前')]>=10)&(g[('n','新')]>=10)]; print(g.to_string())
