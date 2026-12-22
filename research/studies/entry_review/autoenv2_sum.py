import json,glob,pandas as pd,numpy as np
R=pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/env2_2*.json'))]); R=R[R.R_atr.notna()]
ev=lambda X:(X.r3*3-(1-X.r3)).mean()
sm=lambda X:f"{len(X):4}回 3R {X.r3.mean()*100:3.0f}% {ev(X):+.2f}R"
def bins(col,edges,D=R,lab=None):
    for lo,hi in zip(edges[:-1],edges[1:]): print(f'  {lo}〜{hi}:',sm(D[(D[col]>=lo)&(D[col]<hi)]))
V2=R[(R.d1er>=0.2)&(R.drops<15)]
for name,D in (('全部',R),('v2（日足の効率≥0.2・進みすぎでない）の中',V2)):
    print(f'===== {name} {sm(D)}')
    print('H4 の効率（直近 40 本）'); bins('h4er',[0,0.1,0.2,0.35,1.01],D)
    print('H4 の効率（直近 20 本）'); bins('h4er20',[0,0.15,0.3,0.5,1.01],D)
    print('H4 の密集（直近 30 本の値幅が H4 ATR 何本分）'); bins('h4dens',[0,6,9,12,99],D)
    print('H4 のダウ転換の回数（直近 20 日）'); bins('h4flips',[0,1,2,3,5,99],D)
    print('日足のダウ転換の回数（直近 120 日＝123 で上げて 123 で下げて）'); bins('d1flips',[0,1,2,3,99],D)
    print('週足のダウ転換の回数（直近 52 週）'); bins('wflips',[0,1,2,3,99],D)
    print('週足のダウが同じ向き', sm(D[D.wtrend_with==True]),'| 逆',sm(D[D.wtrend_with==False]))
R.to_json('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/env2_all.json',orient='records',force_ascii=False)
