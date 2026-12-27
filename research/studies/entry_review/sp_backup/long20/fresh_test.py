import json,glob,pandas as pd
R=pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/env2_2*.json'))]); R=R[R.R_atr.notna()]
R['year']=R.year.astype(int); NEW=R.year>=2016
ev=lambda X:(X.r3*3-(1-X.r3)).mean()
B=(R.d1er>=0.2)&(R.drops<15); W=R.d1w>=2
cases={'自動の目線だけ':R.d1er>-1,'v2（日足の効率≥0.2・進みすぎでない）':B,'v2＋日足一波目なし':B&W,'v2＋H4 の転換 3 回以上は入らない':B&(R.h4flips<3),
'v2＋H4 の転換 1〜2 回':B&R.h4flips.between(1,2),'v2＋日足の転換 0 回':B&(R.d1flips==0),
'v2＋日足一波目なし＋H4 の転換 3 回以上なし':B&W&(R.h4flips<3),'v2＋日足一波目なし＋H4 の転換 1〜2 回':B&W&R.h4flips.between(1,2)}
for n,m in cases.items():
    out=[]
    for lab,sel in (('見つけた 9 年',~NEW),('新しい 9 年（16〜25）',NEW)):
        X=R[m&sel]; py=sum(ev(g)>0 for _,g in X.groupby('year'))
        out.append(f"{lab} {len(X):3}回 3R {X.r3.mean()*100:3.0f}% {ev(X):+.2f}R（プラス {py}/{X.year.nunique()} 年）")
    print(f'{n}\n   '+'\n   '.join(out))
X=R[B&W&~False]; print('\nv2＋日足一波目なし、新しい年ごと',' '.join(f"{y%100:02d}:{ev(g):+.2f}({len(g)})" for y,g in R[B&W&NEW].groupby('year')))
