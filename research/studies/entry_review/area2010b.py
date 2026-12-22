import json,pandas as pd,numpy as np
R=pd.read_json('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/area2010.json')
def sm(D): return f"{len(D):3} 回  2R 先 {D.r2.mean()*100:3.0f}%  3R 先 {D.r3.mean()*100:3.0f}%  伸び中央 {D.mfe.median():.1f}R  損切り幅 {D.R_atr.median():.2f}ATR"
print('グループごと（損切り＝押しの先 +0.2ATR、10 日以内に 2R・3R に先に届いたか）')
for g in ('▲▼','OK','遅い','その他の入らない','候補'): print(f'  {g:8}',sm(R[R.grp==g]))
C=R[R.grp=='候補']; A=R[R.grp!='遅い'].copy()
print('\n候補を分ける（H4 の段階＝H4 のトレンド始まりからの H1 の更新回数）')
for lo,hi in ((0,5),(6,9),(10,99)): print(f'  更新 {lo}〜{hi}:',sm(C[(C.drops>=lo)&(C.drops<=hi)]))
print('  わからない（H4 が逆向き）:',sm(C[C.drops.isna()]))
print('H4 の戻りからの距離')
for lo,hi in ((0,1),(1.01,2),(2.01,99)): print(f'  {lo}〜{hi}:',sm(C[(C.d>=lo)&(C.d<=hi)]))
print('日足')
print('  日足 同じ向き・更新 0〜6:',sm(C[(C.d1same==True)&(C.d1drops<=6)]))
print('  日足 同じ向き・更新 7〜12:',sm(C[(C.d1same==True)&(C.d1drops>=7)&(C.d1drops<=12)]))
print('  日足 同じ向き・更新 13〜:',sm(C[(C.d1same==True)&(C.d1drops>=13)]))
print('  日足 逆向き:',sm(C[C.d1same==False]))
print('H1 が逆向きのまま:',sm(C[C.counter==True]),'/ それ以外:',sm(C[C.counter==False]))
print('\nエリアで使い分けるルール案（候補に当てた結果）')
late=lambda r: r.drops>=10
rules={'全部':lambda r: True,
 '一律：遅い（更新 10 回以上 かつ 戻りから 2ATR より遠い）を止める':lambda r: not(late(r) and r.d>2.0),
 '進んだら（更新 10 回以上）戻りから 1ATR 以内だけ':lambda r: (not late(r)) or r.d<=1.0,
 '進んだら 戻り 1ATR 以内 かつ H1 が逆向きでない':lambda r: (not late(r)) or (r.d<=1.0 and not r.counter),
 '進んだら 入らない':lambda r: not late(r),
 '日足が進んだ（更新 13 回以上）も止める':lambda r: ((not late(r)) or r.d<=1.0) and not(r.d1same==True and r.d1drops>=13)}
for n,f in rules.items():
    m=C.apply(f,axis=1); print(f'  {n}: 通る',sm(C[m]),' | 落ちる',sm(C[~m]) if (~m).sum() else '')
    lab=R[R.grp!='候補']; ml=lab.apply(f,axis=1); print('      ラベル：通る '+' / '.join(f"{g} {int(ml[lab.grp==g].sum())}/{int((lab.grp==g).sum())}" for g in ('▲▼','OK','遅い','その他の入らない')))
