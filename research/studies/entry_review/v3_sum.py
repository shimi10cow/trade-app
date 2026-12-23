import json,glob,pandas as pd,numpy as np
P='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/'
def load(pre):
    L=[]
    for f in sorted(glob.glob(P+pre+'_20*.json')):
        y=f.split('_')[-1][:4]
        if not y.isdigit(): continue
        X=pd.DataFrame(json.load(open(f))); X['year']=int(y); L.append(X)
    R=pd.concat(L); return R[R.R_atr.notna()]
V1=load('auto'); V3=load('auto3')
ev=lambda X:(X.r3*3-(1-X.r3)).mean(); ev2=lambda X:(X.r2*2-(1-X.r2)).mean()
sm=lambda X:f"{len(X):4}回 3R {X.r3.mean()*100:3.0f}% {ev(X):+.2f}R（2R利確 {ev2(X):+.2f}R） プラス {sum(ev(g)>0 for _,g in X.groupby('year'))}/{X.year.nunique()} 年"
for lab,f in (('前の 9 年（05〜14）',lambda X:X[X.year<2016]),('新しい 9 年（16〜25）',lambda X:X[X.year>=2016]),('全部 18 年',lambda X:X)):
    print(lab); print('  v1 自動の目線（H4 と日足ダウが同じ向き）',sm(f(V1))); print('  v3 日足の広い推進TL割れで日足の向きを先に切り替え',sm(f(V3)))
print('\n年ごと（v1 → v3）')
for y in sorted(V3.year.unique()):
    a=V1[V1.year==y]; b=V3[V3.year==y]; print(f'  {y}: {len(a):3}回 {ev(a):+.2f}R → {len(b):3}回 {ev(b):+.2f}R')
# trades only in v3 (the new early-switch ones)
k=lambda X:set(zip(X.year,X.t))
only=V3[[ (y,t) not in k(V1) for y,t in zip(V3.year,V3.t)]]
print('\nv3 で新しく増えた候補（v1 にない）',sm(only))
gone=V1[[ (y,t) not in k(V3) for y,t in zip(V1.year,V1.t)]]
print('v3 で消えた候補（v1 にある）',sm(gone))
