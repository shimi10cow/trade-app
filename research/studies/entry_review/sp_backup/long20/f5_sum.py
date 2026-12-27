import json,glob,pandas as pd,numpy as np
L=[]
for f in sorted(glob.glob('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/f5_20*.json')):
    X=pd.DataFrame(json.load(open(f))); X['year']=int(f[-9:-5]); L.append(X)
R=pd.concat(L); R=R[R.R_atr.notna()]; R['P']=np.where(R.year<2016,'前','新')
ev=lambda X:(X.r3*3-(1-X.r3)).mean()
def sm(X,col='r3',w=3):
    X=X[X[col].notna()]; e=(X[col]*w-(1-X[col])).mean(); return f"{len(X):4}回 {e:+.2f}R"
def both(m,col='r3',w=3): return f"前 {sm(R[m&(R.P=='前')],col,w)} ｜ 新 {sm(R[m&(R.P=='新')],col,w)}"
allm=R.year>0
print('全部（3R 利確、損切り＝直近 4 時間の押しの先）',both(allm))
print('\n(1) H4 が転換する前の、逆向きの切り上げ（売りなら安値の切り上げ）の回数')
for lo,hi in ((0,0),(1,1),(2,2),(3,99)): print(f'  {lo}〜{hi} 回:',both(R.accum.between(lo,hi)))
print('  H4 が逆向き（数えられない）:',both(R.accum.isna()))
print('  切り上げ 2 回以上 かつ H4 の初め（更新 5 回以下）:',both((R.accum>=2)&(R.drops<=5)))
print('\n(2) 水平の砦（押しの先から 0.3ATR4 以内にある H4 の山・谷の数、120 日）')
for lo,hi in ((0,0),(1,1),(2,3),(4,99)): print(f'  {lo}〜{hi} 個:',both(R.fort.between(lo,hi)))
print('  山と谷の両方がある（出入口・役割の入れ替わり）:',both(R.fort_both==True),'｜ ない:',both(R.fort_both==False))
print('\n(4) 広い線（急な線が割れた後に戻した線）に 48 時間以内に触れて、まだ生きている')
w=R.wide.fillna('')!=''; c=R.ctx.fillna('')!=''
print('  広い線あり:',both(w),'｜ なし:',both(~w))
print('  今の推進TLの流れあり:',both(c),'｜ どちらもなし:',both(~w&~c))
for tf in ('D1','H4','H1'): print(f'  広い線 {tf}:',both(R.wide.fillna('').str.contains(tf)))
print('\n(3) 損切りを M15 の直近の山・谷の外（あなたの損切り）にした時')
print('  損切り幅 中央',R.sw_R.median().round(2),'ATR4（今の測り方',R.R_atr.median().round(2),'）')
print('  2R 利確:',both(allm,'sw_r2',2),'  3R 利確:',both(allm,'sw_r3',3))
X=R[R.tp_hit.notna()]; X=X.assign(evtp=np.where(X.tp_hit==1,X.tp_rr,-1))
for p in ('前','新'):
    Z=X[X.P==p]; print(f'  利確を次の H4 の山・谷（構造）にした時 {p}: {len(Z)}回 当たり {Z.tp_hit.mean()*100:.0f}% 平均 RR {Z.tp_rr.median():.1f} 期待値 {Z.evtp.mean():+.2f}R')
R.to_json('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/f5_all.json',orient='records',force_ascii=False)
