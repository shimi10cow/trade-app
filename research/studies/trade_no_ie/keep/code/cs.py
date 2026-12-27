import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('z2.py').read().split("if __name__=='__main__':\n    with Pool")[0])
gx_=gb((5,10,15,20,25)); ME=T(-1); f=sorted(d for d in fz(Z('NASDAQ100',1,60),-1.46)-ex['buy']); X=X_['buy']
for nm,e_ in(('除外なし',set()),('五十日(10/15/20/25)',gb((10,15,20,25))),('+月末',gb((10,15,20,25))|ME),('+G4の日',gb((10,15,20,25))|ME|S3)):
    g=[d for d in f if d not in e_]; print('G5買',nm,sum(d in X for d in g),'/',len(g),'落とした実取引',[S_(d) for d in f if d in e_ and d in X],'残り空振り' ,[S_(d) for d in g if d not in X] if len(g)<30 else '')
gs=sorted(d for d in {d for d in C if d<=L1 and Z('NASDAQ100',1,60).get(d,0)>=1.46}-ex['sell']); print('G5売 五十日等での実績',[(S_(d),d in X_['sell']) for d in gs if d in gb((10,15,20,25))|ME|S3])
L=lambda p:np.log(DX[p].c)
cur={'EUR':L('EUR/USD'),'GBP':L('GBP/USD'),'AUD':L('AUD/USD'),'JPY':-L('USD/JPY'),'CHF':-L('USD/CHF')}; cur['USD']=cur['EUR']*0
CF={c:[] for c in cur}
for un,U in(('6通貨',['EUR','GBP','AUD','JPY','CHF','USD']),('5通貨CHF抜',['EUR','GBP','AUD','JPY','USD']),('4通貨',['EUR','GBP','JPY','USD']),('5通貨AUD抜',['EUR','GBP','JPY','CHF','USD'])):
    for c in U:
        oth=[x for x in U if x!=c]
        for k in(1,2,3,5):
            m=sum(cur[c]-cur[x] for x in oth)/len(oth); r=m.diff(k); CF[c].append((f'{c}強さ[{un}] {k}d%',(r*100).shift(1)))
            for N in(20,60,120): CF[c].append((f'{c}強さ[{un}] {k}d/σ{N}',(r/r.rolling(N).std()).shift(1)))
            for N in(20,60): CF[c].append((f'{c}強さ[{un}]ペア別z平均 {k}d σ{N}',(sum((cur[c]-cur[x]).diff(k)/(cur[c]-cur[x]).diff(k).rolling(N).std() for x in oth)/len(oth)).shift(1)))
FE=[x for v in CF.values() for x in v]
fr={d for d in C if d.weekday()==4}
Q=[(k,(TT[k][0],TT[k][1])) for k in('J','K1','K2','M')]+[('K1(金曜除く)',(TT['K1'][0],fr)),('F欧のみ(木金)',(TT['F欧のみ'][0],TT['F欧のみ'][1]|{d for d in C if d.weekday()<3})),('M(EURorCHF)',(TT['M'][0]|dset('M','USD/CHF','buy'),set()))]
if __name__=='__main__':
    with Pool(4) as pl:
        for k,n_,R in pl.imap(scan,Q): print('##',k,n_); [print('  ',*r) for r in R]
