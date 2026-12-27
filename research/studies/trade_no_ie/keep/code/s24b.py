import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('score24.py').read())
g=A[(A.strategy=='H')&(A.date<=L1)]; a={(r.date,r.pair,r.dir) for r in g.itertuples()}; f={x for x in R_['H'] if x[0]<=L1}
print('H脚別 曜日',{p:{'月火水木金'[w]:f"{sum(x in a for x in f if x[1]==p and x[0].weekday()==w)}/{sum(x[1]==p and x[0].weekday()==w for x in f)}" for w in range(5)} for p in('NASDAQ100',UJ,CH)}); print('非金曜の空振り',[(S_(d),p) for d,p,s in sorted(f-a) if d.weekday()!=4])
print('3/31 CHF',A[(A.date==dt.date(2025,3,31))&(A.pair==CH)][['lot','r','pips','strategy','時刻照合']].to_string())
print('H P/L',g.groupby('pair').pl.sum().to_dict())
print('7/31',A[(A.date==dt.date(2025,7,31))][['pair','dir','lot','r','pl','pips','strategy','時刻照合']].to_string())
print('月末AUD', [(S_(d),len(A[(A.date==d)&(A.pair==Au)&(A.dir=='buy')])) for d in sorted(T(-1)) if d<=L1 and up(d)])
F_=A[A.strategy=='F'].copy(); 
def sub(d):
    if d in T(-3): return '①月末3営業日前'
    if d.month==12 and d.day>=15: return '②12月後半'
    if d in Lx: return '③NASDAQ下落'
    return '④/その他'
Lx={r.date for r in F_[F_.pair==Au].itertuples()}|{d for d,p,s in R_['F'] if p==Au}
F_['sub']=F_.date.map(sub); f=R_['F']; a={(r.date,r.pair,r.dir) for r in F_.itertuples()}
for k,x in F_.groupby('sub'):
    ff={y for y in f if sub(y[0])==k}; aa={y for y in a if sub(y[0])==k}; print(k,len(x),'損益万',round(x.pl.sum()/1e4,1),x.groupby('pair').pl.sum().div(1e4).round(1).to_dict(),'発火',len(ff),'的中',len(ff&aa),'実際',len(aa),'日数',len({y[0] for y in ff&aa}),'/',len({y[0] for y in ff}))
