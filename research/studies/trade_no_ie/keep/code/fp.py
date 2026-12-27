import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('cs.py').read().split("if __name__=='__main__':\n    with Pool")[0])
FD=dict(FE); by=collections.defaultdict(set)
for r in A.itertuples(): by[r.date].add(r.strategy+('+' if r.dir=='buy' else '-') if r.strategy in('G5','H','S') else r.strategy)
def ctx(d):
    o=[]
    for n_,s in(('ME',ME),('T2',T(-2)),('T3',T(-3)),('五十',gb((5,10,15,20,25))),('JP休',JPH),('米休',USH),('米休明',aft),('最終金',lastFri)):
        if d in s: o.append(n_)
    if d-dt.timedelta(1 if d.weekday() else 3) in JPH|USH: o.append('前日休')
    return '/'.join(o)
KK=[('J','GBP強さ[4通貨]ペア別z平均 1d σ60',-1,.82),('K1','JPY強さ[5通貨CHF抜] 3d/σ60',1,1.26),('K2','EUR強さ[5通貨CHF抜]ペア別z平均 3d σ60',1,.99),('M','USD強さ[4通貨] 1d/σ60',1,1.6)]
for k,fn,sg,th in KK:
    s=FD[fn]; X=TT[k][0]; fire=[d for d in C if d<=L1 and s.get(d,np.nan)*sg>=th]
    print('##',k,fn,sum(d in X for d in fire),'/',len(fire),'(',len(X),')')
    print('  空振り',*[f"{S_(d)}[{s[d]:.2f} {ctx(d)} {','.join(sorted(by[d]))}]" for d in fire if d not in X],sep='\n    ')
    print('  条件外の実取引',*[f"{S_(d)}[{s[d]:.2f} {ctx(d)}]" for d in sorted(X) if d not in fire and d<=L1])
    hc=collections.Counter(x for d in fire if d in X for x in ctx(d).split('/')); fc=collections.Counter(x for d in fire if d not in X for x in ctx(d).split('/')); print('  的中側',dict(hc),'空振り側',dict(fc),'曜日',[(w,sum(d in X and d.weekday()==w for d in fire),sum(d.weekday()==w for d in fire)) for w in range(5)])
