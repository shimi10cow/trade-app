import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('cs.py').read().split("gx_=gb((5")[0])
for d,sh in((dt.date(2025,3,27),60),(dt.date(2026,3,27),60),(dt.date(2025,12,26),0)):
    q=A[(A.date==d)&(A.pair==UJ)&(A.dir=='buy')&(A.r>.55)]
    print(S_(d),'実際',q.pips.round(1).tolist(),q.strategy.tolist(),{k:round(float(mdl(q.head(1),RR[k][0],RR[k][1]+sh,RR[k][2]+sh)[0][0]),1) for k in('G4','G5','G2')},'z60',round(float(Z('NASDAQ100',1,60).get(d)),2))
r=DX['NASDAQ100'].c.pct_change(); za=(r/r.rolling(60).std()).shift(1); zb=(r/r.rolling(60).std().shift(1)).shift(1); zl=np.log(DX['NASDAQ100'].c).diff(); zl=(zl/zl.rolling(60).std()).shift(1)
days_=[d for d in C if d<=L1]; two={dt.date(2025,3,27),dt.date(2026,3,27)}; gm=gb((10,15,20,25))|T(-1)
hb,hs=TT['H買'][0],TT['H売'][0]; gbuy=X_['buy']|two; gsell=X_['sell']
for nm,z in(('当日込みσ',za),('前日までσ',zb),('対数',zl)):
    o=[]
    for lab_,X,sg,ts,e in(('H買',hb,-1,(1.95,2.0),set()),('H売',hs,1,(1.95,2.0),set()),('G5買(五十日・月末除く)',gbuy,-1,(1.45,1.5),ex['buy']|gm),('G5売',gsell,1,(1.45,1.5),ex['sell'])):
        for t in ts:
            f=[d for d in days_ if z.get(d,0)*sg>=t and d not in e]; o.append(f"{lab_}{t}: {sum(d in X for d in f)}/{len(f)}({len(X-e)}) 空振り{[S_(d) for d in f if d not in X]}")
    print(nm,*o,sep='\n   ')
