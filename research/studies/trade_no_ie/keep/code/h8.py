import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h5.py').read().split("o=[]\nLs=")[0].replace("; o=[]",""))
back=bwd('America/New_York',np.array([-420]))[:,0]; fw=fwd('America/New_York',np.array([-360]))[:,0]; e8=np.array([pr(T(x,'Asia/Tokyo',480+60*SH(x)))[0] for x in g.date]); x17=bwd('America/New_York',np.array([1020]))[:,0]; x16=bwd('America/New_York',np.array([960]))[:,0]
lot=g.lot.values; u=g.uj.values; y=g.y.values
def rep(n,m,act):
    e=np.abs(m-act); print(f'{n:34s} 3%か2bp以内 {(e<np.maximum(2,.03*abs(act))).sum():2d}  10%か5bp以内 {(e<np.maximum(5,.1*abs(act))).sum():2d}/34 誤差中央値 {np.median(e):.1f}bp 相関 {np.corrcoef(m,act)[0,1]:.3f} 合計 {(m*b/1e4).sum()/1e4:.1f}万 / 実際 {g.pl.sum()/1e4:.1f}万')
for nm,E in(('入8:00',e8),('入 前日終値',back),('入 当日始値',fw)):
    for xn_,x in(('出NY17',x17),('出NY16',x16)):
        rep(f'{nm} {xn_} ポイント式',(s*(x-E)-3)*lot*u/b*1e4,z); rep(f'{nm} {xn_} %式0.83',.83*s*(x/E-1)*1e4-.8,z)
