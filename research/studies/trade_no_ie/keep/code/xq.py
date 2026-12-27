import pandas as pd,glob,numpy as np,json,sys
X=sys.path[0]+'/xm/'
m=json.load(open(X+'manifest.json')); 
for n,e in m.items(): s=e['spec']; print(n,{k:s[k] for k in('point','trade_contract_size','volume_min','volume_step','swap_long','swap_short')})
L=lambda n,tf:pd.concat([pd.read_csv(f,parse_dates=['time']) for f in sorted(glob.glob(f'{X}{n}_{tf}_*'))]).set_index('time')
print('年ごとの本数(M15)と、スプレッド中央値(pips/pt)')
T={};U={}
for n in m:
    d=L(n,'M15'); pip=1 if n=='US100' else .01 if n.endswith('JPY') else .0001; g=d.groupby(d.index.year); T[n]=g.size(); U[n]=(g.spread.median()*m[n]['spec']['point']/pip).round(2)
    assert d.index.is_unique and (d.high>=d.low).all()
print(pd.DataFrame(T).T.fillna(0).astype(int).to_string()); print(pd.DataFrame(U).T.to_string())
u=L('USDJPY','M1'); print('USDJPY M1 年本数',u.groupby(u.index.year).size().to_dict()); print('M1 spread中央値pips',(u.groupby(u.index.year).spread.median()*.1).round(2).to_dict(),'0の割合',(u.groupby(u.index.year).spread.apply(lambda s:(s==0).mean())).round(2).to_dict())
