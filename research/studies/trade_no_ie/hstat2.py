import json,pandas as pd,numpy as np
src=open('lots.py').read(); a=src.index("C={s:pd"); b=src.index("t=pd.DataFrame"); yr=9.34
M=pd.read_pickle('ub_new.pkl').sort_values('et'); M['pr']=M.pair.str.replace('/',''); exec(src[a:b])
M['pr']=M.pr.replace('NASDAQ100','US100'); nq=(M.pair=='NASDAQ100').values
M['mult']=np.where(nq,.82,mult); stop=np.where(nq,.05,np.where(M.s=='B',40,150)*pip/M.entry); M['one']=M.p/M.mult*100; M['R']=M.p/(M.mult*stop); o={}; fam={}
print('R範囲',M.R.min(),M.R.max(),M.isna().sum().sum())
for (s,p),g in M.groupby(['s','pr']):
    x=g.R; e=x.cumsum(); y=g.date.astype(str).str[:4].astype(int); pos,neg=g.one[g.one>0],g.one[g.one<=0]
    o[f'IE{s}@{p}']=[int(y.min()),int(y.max()),len(x),int((x>0).sum()),int((x<=0).sum()),round((x>0).mean()*100,1),round(x.mean(),3),round(x[x>0].sum()/max(-x[x<0].sum(),1e-9),2),round((e.cummax().clip(lower=0)-e).max(),1),round(len(x)/yr,1),round(x.sum()/yr,1),round(-neg.mean(),3) if len(neg) else 0,round(pos.mean(),3),round(g.one.sum()/yr,3)]
for s,g in M.groupby('s'): fam['IE'+s]=dict(avg=round(g.R.mean(),3),sd=round(g.R.std(),3))
json.dump(dict(o=o,fam=fam),open('hstat.json','w'),separators=(',',':')); print(open('hstat.json').read())
