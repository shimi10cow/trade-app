s=open('cmpb.py').read().split("Z=pd.read_pickle")[0]; exec(s)
q=z[z.y==2016]; g=q.groupby('d').r.agg(['size','sum']).sort_values('sum'); print(g.head(8).round(1).to_string()); print('月別',q.groupby([d.month for d in q.d]).r.sum().round(0).to_dict(),'取引',len(q))
v=[]
for n in(1,2,3,99):
    t=z[z.y<2025].sort_values('d').groupby('d').head(n); v.append((n,round(t.r.sum()/13,1),t[t.y==2016].r.sum().round(0)))
print('1日の上限n件(年平均%,2016%)',v)
