from s1 import px
import pandas as pd,numpy as np
A=pd.read_pickle('w25/final.pkl'); g=A[(A.strategy=='M')&A.pips.notna()]; print(g[['date','pair','dir','lot','pips']].to_string())
for tz in('JST','LDN','NY'):
    off=np.arange(-300,4300,30); V=np.full((len(g),len(off)),np.nan)
    for p in g.pair.unique(): k=(g.pair==p).values; V[k]=px(p,list(g.date[k]),tz,off)
    s=np.where(g.dir=='buy',1,-1); y=g.pips.values; o=[]
    for i in range(len(off)):
        e=s[:,None]*(V-V[:,[i]])-y[:,None]; n=(np.abs(e-2)<2.6).sum(0); md=np.nanmedian(np.abs(e-2),axis=0)
        o+=[(int(n[j]),round(float(md[j]),1),off[i]/60,off[j]/60) for j in range(i+1,len(off))]
    o.sort(key=lambda t:(-t[0],t[1])); print(tz,len(g),o[:4])
