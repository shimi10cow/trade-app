import json,glob,pandas as pd,numpy as np
R=pd.concat([pd.DataFrame(json.load(open(f))) for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/env_2*.json'))]); R=R[R.R_atr.notna()]
ev=lambda X:(X.r3*3-(1-X.r3)).mean()
def sm(X): return f"{len(X):4} 回 3R {X.r3.mean()*100:3.0f}% 期待値 {ev(X):+.2f}R" if len(X) else '   0 回'
def yrs(X,m):
    return ' '.join(f"{y%100:02d}:{ev(g[m[g.index]] if False else g):+.1f}" for y,g in X[m].groupby('year'))
print('全部',sm(R))
print('\n日足の形（直近の山 2 つ・谷 2 つ）')
for k in ('上昇','下降','レンジ','わからない'):
    X=R[R.d1s==k]; print(f'  {k}: 同じ向き',sm(X[X.d1_with]),'| 逆向き',sm(X[(~X.d1_with)&(k!='レンジ')]) if k in('上昇','下降') else sm(X))
print('週足の形')
for k in ('上昇','下降','レンジ','わからない'):
    X=R[R.ws==k]; print(f'  {k}: 同じ向き',sm(X[X.w_with]),'| 逆向き',sm(X[(~X.w_with)]) if k in('上昇','下降') else sm(X))
print('\n日足のトレンドの効率（直近 40 本、1＝一直線、0＝行って来い）')
for lo,hi in ((0,0.1),(0.1,0.2),(0.2,0.35),(0.35,1.01)): print(f'  {lo}〜{hi}:',sm(R[(R.d1er>=lo)&(R.d1er<hi)]))
print('週足の効率（直近 26 本）')
for lo,hi in ((0,0.15),(0.15,0.3),(0.3,1.01)): print(f'  {lo}〜{hi}:',sm(R[(R.wer>=lo)&(R.wer<hi)]))
print('\n直近 60 日の値幅の中の位置（入る向きで 0＝逆端、1＝入る向きの端）')
for lo,hi in ((0,0.33),(0.33,0.66),(0.66,1.01)): print(f'  {lo}〜{hi}:',sm(R[(R.pos>=lo)&(R.pos<hi)]))
print('直近 60 日の値幅（日足 ATR 何本分）')
for lo,hi in ((0,6),(6,9),(9,13),(13,99)): print(f'  {lo}〜{hi}:',sm(R[(R.width>=lo)&(R.width<hi)]))
print('日足の波（日足トレンドが始まってから入る向きの山・谷の数）')
for lo,hi in ((0,1),(2,3),(4,6),(7,99)): print(f'  {lo}〜{hi}:',sm(R[(R.d1w>=lo)&(R.d1w<=hi)]))
print('  日足が逆向き:',sm(R[R.d1w.isna()]))
print('\n組み合わせと年ごと（期待値、年は下 2 桁）')
cases={'日足も週足も同じ向きの形':(R.d1_with)&(R.w_with),
 '日足がレンジでない':R.d1s!='レンジ','週足がレンジでない':R.ws!='レンジ',
 '日足の効率 0.2 以上':R.d1er>=0.2,
 '日足の効率 0.2 以上 かつ 進みすぎでない':(R.d1er>=0.2)&(R.drops<15),
 '日足・週足の形が同じ向き かつ 進みすぎでない':(R.d1_with)&(R.w_with)&(R.drops<15)}
for n,m in cases.items():
    X=R[m]; print(f'  {n}:',sm(X),'| 外',sm(R[~m])); print('      年ごと',' '.join(f"{int(y)%100:02d}:{ev(g):+.2f}({len(g)})" for y,g in X.groupby('year')))
R.to_json('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/env_all.json',orient='records',force_ascii=False)
