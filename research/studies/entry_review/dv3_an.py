import pandas as pd, numpy as np
X=pd.read_pickle('dv3_sig.pkl')
X['差_相対']=X.差-X.groupby('aid').差.transform('mean')      # within-area
X['先2_相対']=X.先2ATR-X.groupby('aid').先2ATR.transform('mean')
feat=['順番','安値から_ATR1','安値から_時間','損切り幅_ATR4','切り上げ済','M15山谷数','H1調整TL抜け後','H1仮ダウ順','H1主ダウ順','H4仮ダウ順','H4主ダウ順',
 'H1MA並び順','価格_H1MA20上','価格_H4MA20との差_ATR4','箱の中','安値が箱に届いた','箱からの距離_ATR1','落ち方の速さ','M15調整の長さ']
r=[]
for f in feat:
    v=X[f]
    if v.nunique()<=2:
        g=X.groupby(v)
        r.append((f,'0/1', *[round(x,2) for x in (g.差_相対.mean().get(0,np.nan),g.差_相対.mean().get(1,np.nan),g.先2_相対.mean().get(0,np.nan),g.先2_相対.mean().get(1,np.nan))], int((v==1).sum()),
          round(X[X.期=='新'].groupby(f).差_相対.mean().diff().iloc[-1],2), round(X[X.期=='旧'].groupby(f).差_相対.mean().diff().iloc[-1],2) if X[X.期=='旧'][f].nunique()>1 else np.nan))
    else:
        q=pd.qcut(v.rank(method='first'),3,labels=['低','中','高']); g=X.groupby(q,observed=False)
        d=g.差_相対.mean(); p=g.先2_相対.mean()
        r.append((f,'3分位',round(d['低'],2),round(d['高'],2),round(p['低'],2),round(p['高'],2),int(len(v)),
          round(X[X.期=='新'].groupby(q[X.期=='新'],observed=False).差_相対.mean().pipe(lambda s:s['高']-s['低']),2),
          round(X[X.期=='旧'].groupby(q[X.期=='旧'],observed=False).差_相対.mean().pipe(lambda s:s['高']-s['低']),2)))
R=pd.DataFrame(r,columns=['特徴','型','差_低/0','差_高/1','先2_低/0','先2_高/1','n','新で高-低','旧で高-低'])
print(R.to_string())
print('\n種類', X.groupby('種類')[['差_相対','先2_相対']].mean().round(2).to_dict())
print('\n順番別（エリアの中の何番目の合図か）'); print(X.groupby(X.順番.clip(upper=8))[['差','差_相対','先2ATR']].mean().round(2).T.to_string())
B=X[X.最良]; print('\n最良の合図 n',len(B),' 順番の中央',B.順番.median(),' 合図数の中央',X.groupby('aid').合図数.first().median())
print('最良 vs その他 (中央値)'); print(X.groupby('最良')[feat].median().T.round(2).to_string())
