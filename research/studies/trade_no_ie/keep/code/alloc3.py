import numpy as np,pandas as pd,io,contextlib
src=open('ubmtm.py').read().split("print(M.dir.unique())")[0]; exec(src)
G5=M.s.isin(['G1','G2','G3','G4','G5']); u=np.load('ub_paths.npz')['u']*.01; yr=9.34; H1=G.year<2022; lev=np.zeros(n)
w1=path(M[~G5],vn); w2=path(M[G5],vn); assert abs(w1.sum()+w2.sum()-np.load('ub_paths.npz')['w'].sum())<1e-6
def dds(p): s=np.cumsum(p); return (np.maximum.accumulate(np.maximum(s,0))-s).max()
def ddc(p): s=np.cumprod(1+p); return (1-s/np.maximum.accumulate(np.maximum(s,1))).max()
for nm,a,b in(('全部1.0',1,1),('G1-5だけ半分',1,.5),('全部0.5',.5,.5),('全部0.75',.75,.75)):
    w=a*w1+b*w2
    for k,q in(('新だけ',w),('合算',u+w)): print(nm,k,'年',round(q.sum()/yr*100),'含みDD単利',round(dds(q)*100,1),'複利',round(ddc(q)*100,1),'複利年利',round((np.prod(1+q)**(1/yr)-1)*100),'最悪日',round(pd.Series(q,G).resample('D').sum().min()*100,1),'効率前後',[round(x.sum()/(len(x)/8766)/dds(x),1) for x in(q[H1],q[~H1])])
print('G1-5 利益割合',round(w2.sum()/(w1.sum()+w2.sum()),2))
P=pd.concat([pd.DataFrame(dict(e=U.et,p=U.R*.01)),pd.DataFrame(dict(e=M.et,p=M.p*np.where(G5,.5,1)))]).sort_values('e').p; print('合算 回/年',round(len(P)/yr),'勝率',round((P>0).mean()*100,1),'PF',round(P[P>0].sum()/-P[P<0].sum(),2),'決済DD単利',round(dds(P.values)*100,1))
