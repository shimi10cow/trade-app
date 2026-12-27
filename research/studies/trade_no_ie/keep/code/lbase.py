import io,contextlib,sys
sys.argv=['x']; src=open('long.py').read().split('# S\ndS=')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
S=pd.read_pickle('long_tr.pkl'); O=pd.read_pickle('long_sum.pkl').set_index('記号')
C0=np.array(C); wd=np.array([d.weekday() for d in C]); out=[]
for n,(tz,a,b) in SPT.items():
    acc=[]; g0=S[(S.s==n)&(S.pair!=NQ)]
    for (p,s),g in g0.groupby(['pair','dir']):
        ds=set(g.date); ok=[d for d in C if d not in ds and (n not in('A',) or d.weekday()>0)]
        ex=np.array([60 if tz!='NY' and quirk(d) else 0 for d in ok]); u,_=at_open(p,ts(ok,tz,a+ex)); v,_=at_open(p,ts(ok,tz,b+ex)); r=(1 if s==b_ else -1)*(v-u)*mult(p); acc.append((len(g),np.nanmean(r),g.gross.mean()))
    w=np.array(acc); m=lambda j:(w[:,0]*w[:,j]).sum()/w[:,0].sum(); x=g0.groupby('date').gross.mean(); t=(m(2)-m(1))/(x.std()/len(x)**.5); out.append((n,round(m(2),1),round(m(1),1),round(t,1)))
print(pd.DataFrame(out,columns=['記号','対象日の平均pips(コスト前)','それ以外の日の同じ時刻','差のt']).to_string(index=False))
c2=S.assign(p2=(S.gross-2*S.cost)*S.ypp); print('コスト2倍(万)',c2.groupby('s').p2.sum().div(1e4).round(1).to_dict(),'2025-26',c2[[d.year>2024 for d in c2.date]].groupby('s').p2.sum().div(1e4).round(1).to_dict())
h=S[S.pair==NQ].sort_values('date'); ds=list(h.date); T_=ts(ds,'NY',-420)
k=np.searchsorted(TI[NQ],T_); op_=OP[NQ][k]; gp=(TI[NQ][k]-T_)/3600; sg_=np.where(h.dir==b_,1,-1); xx=last(NQ,ts(ds,'NY',1095)); r2=sg_*(xx/op_-1)*1e4; y=np.array([d.year for d in ds])
print('H NASDAQ 平均bp 前日の最後の値で入る',round(h.gross.mean(),1),'再開後の最初の値で入る',round(r2.mean(),1),'万円',[(a,b,round(((r2-h.cost.values)*h.ypp.values)[(y>=a)&(y<=b)].sum()/1e4,1)) for a,b in((2011,2018),(2019,2024),(2025,2026))],'再開までの時間 中央/最大',np.median(gp),gp.max())
rng=np.random.default_rng(1)
for n in('A','F','S','G5'):
    g=S[S.s==n].sort_values('pl',ascending=False); print(n,'上位5%を除く(万)',round(g.pl.iloc[int(len(g)*.05):].sum()/1e4,1))
