import re
s=open('bt6.py').read().replace("if __name__=='__main__':","if True:"); i=s.index("    run('A2"); j=s.index("    tot=[]"); s=s[:i]+s[j:]
exec(s)
uj=D['USDJPY']; k=lambda p,d:.2*(1000 if p.endswith('JPY') else 10*uj[d]*(1 if p in('EURUSD','GBPUSD','AUDUSD') else 1/D['USDCHF'][d] if p=='USDCHF' else D['GBPUSD'][d] if p=='EURGBP' else D['AUDUSD'][d]))/1e4
z['r']=[x*k(p,d) for d,p,x in zip(z.d,z.p,z.x)]
Z=pd.read_pickle('w25/longrun.pkl'); a=pd.Series([34,103,42,85,117,56,51,69,120,31,184,84,66],range(2012,2025)); S=z.groupby('y').r.sum().loc[2012:2024]; q=z[z.y<2025]; print('S PF',round(q.r[q.r>0].sum()/-q.r[q.r<0].sum(),2),'取引/年',round(len(q)/13,1),'日/年',round(q.d.nunique()/13,1),'年%',S.round(0).to_dict())
P_=Z.pivot_table(index='y',columns='rule',values='r',aggfunc='sum').loc[2012:2024].fillna(0); b=P_.sum(axis=1)
def st(n,x): print(f'{n:14s} 相関 {np.corrcoef(x,a)[0,1]:.3f} 平均 {x.mean():.0f} 平均ずれ {np.abs(x-a).mean():.0f}')
print('作者平均',round(a.mean(),1)); st('S抜き',b); st('S込み',b+S); st('S,H抜き',b-P_.H); 
for r in P_: st('−'+r,b-P_[r])
rng=np.random.default_rng(0); cc=[np.corrcoef(b.values,rng.permutation(a.values))[0,1] for _ in range(20000)]; print('並べ替え検定 p',(np.sum(np.array(cc)>=np.corrcoef(b,a)[0,1])+1)/20001)
vol=D['USDJPY'].pct_change().abs(); vy=vol.groupby([d.year for d in vol.index]).mean().loc[2012:2024]; nv=D['NAS100USD'].pct_change().abs(); ny=nv.groupby([d.year for d in nv.index]).mean().loc[2012:2024]; print('参考:値動きの大きさだけとの相関',round(np.corrcoef(vy,a)[0,1],2),round(np.corrcoef(ny,a)[0,1],2))
