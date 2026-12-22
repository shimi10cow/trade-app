import json,glob,pandas as pd,numpy as np
R=pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/auto_2*.json'))])
R=R[R.R_atr.notna()]
def sm(X): return f"{len(X):4} 回 2R {X.r2.mean()*100:3.0f}% 3R {X.r3.mean()*100:3.0f}% 中央 {X.mfe.median():.1f}R 期待値(3R) {(X.r3*3-(1-X.r3)).mean():+.2f}R"
print('全部（自動の目線、9 年）',sm(R))
print('\n段階（H4 のトレンド始まりからの H1 の更新回数）')
for lo,hi in ((0,2),(3,5),(6,9),(10,14),(15,999)): print(f'  {lo}〜{hi}:',sm(R[(R.drops>=lo)&(R.drops<=hi)]))
print('\n戻し率')
for lo,hi in ((0,0.3),(0.3,0.5),(0.5,0.7),(0.7,99)): print(f'  {lo*100:.0f}〜{hi*100:.0f}%:',sm(R[(R.retr>=lo)&(R.retr<hi)]))
print('\n組み合わせ')
st=(R.drops>=6)&(R.drops<=9); rt=(R.retr>=0.3)&(R.retr<0.5); nl=R.drops<10
for n,m in (('中盤 6〜9',st),('戻し 30〜50%',rt),('進んでいない <10',nl),('進んでいない かつ 戻し 30〜50%',nl&rt),('中盤 かつ 戻し 30〜50%',st&rt)):
    print(f'  {n}:',sm(R[m]),'| 外',sm(R[~m]))
print('\n年ごと（全部 → 進んでいない かつ 戻し 30〜50%）')
for y,X in R.groupby('year'):
    m=(X.drops<10)&(X.retr>=0.3)&(X.retr<0.5); print(f'  {y}: {sm(X)}  →  {sm(X[m])}')
