import pandas as pd, numpy as np, itertools, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad')
X=pd.read_pickle('dv2_trades.pkl')
F={'wave':[None,('wave',lambda v:v.bo==0),('wave',lambda v:v.bo<=1),('wave',lambda v:v.bo>=2)],
 'pTL':[None,('推進TL生',lambda v:v.pTL.isin(['alive','touch'])),('推進TLタッチ',lambda v:v.pTL=='touch'),('推進TL割れ無',lambda v:v.pTL!='broken')],
 'd1':[None,('日足順',lambda v:v.d1=='same'),('日足逆',lambda v:v.d1=='opp')],
 'w1':[None,('週足順',lambda v:v.w1=='same'),('週足逆',lambda v:v.w1=='opp')],
 'over':[None,('動きすぎ無',lambda v:~v.over)],
 'range':[None,('レンジ無',lambda v:~v.range)],
 'loc':[None,('出入口',lambda v:v.gate),('2回線',lambda v:v.line2),('どちらか',lambda v:v.gate|v.line2)]}
keys=list(F)
H=(X.half=='前03-14').values
def evalrules(y):
    out=[]
    for combo in itertools.product(*[F[k] for k in keys]):
        M=np.ones(len(X),bool); name=[]
        for c in combo:
            if c: M&=c[1](X).values; name.append(c[0] if c[0]!='wave' else '')
        a=M&H; b=M&~H
        if a.sum()<30 or b.sum()<30: continue
        out.append((combo,a.sum(),b.sum(),y[a].mean(),y[b].mean()))
    return out
y=X.差10.values
res=evalrules(y)
def nm(combo):
    r=[]
    for k,c in zip(keys,combo):
        if not c: continue
        if k=='wave':
            r.append({0:'3波狙い',1:'5波まで',2:'遅い押し'}[[None,0,1,2][F['wave'].index(c)]] if False else ['','3波狙いだけ','5波まで','遅い押しだけ'][F['wave'].index(c)])
        else: r.append(c[0])
    return '・'.join(r) or '条件なし'
R=pd.DataFrame([(nm(c),a,b,x,z) for c,a,b,x,z in res],columns=['形','前n','後n','前差10','後差10'])
R['最小']=R[['前差10','後差10']].min(axis=1)
print('rules',len(R),'both>0',(R.最小>0).sum())
# null: permute outcomes within halves
rng=np.random.default_rng(0); cnt=[]
for _ in range(20):
    yy=y.copy(); yy[H]=rng.permutation(yy[H]); yy[~H]=rng.permutation(yy[~H])
    rr=evalrules(yy); cnt.append(sum(min(x,z)>0 for _,_,_,x,z in rr))
print('null both>0: mean',np.mean(cnt),'max',max(cnt))
print(R.sort_values('最小',ascending=False).head(25).round(2).to_string())
R.to_pickle('dv2_rules.pkl')
