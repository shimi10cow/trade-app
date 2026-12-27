import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('an7.py').read().split("print()\nuj=")[0])
O='/home/user/fx_trade_analysis/'
x=x.copy(); aft={nxt(t) for t in US}; T3={bd[m][-3] for m in mon}
def g(r):
    if not r.fam.startswith('G'): return r.fam
    if r.dir=='sell': return 'G1 日米の祝日 ドル円売り' if r.date in JP|US else 'G3 最終金曜 ドル円売り' if r.date in lastFri else 'G5 ナスダック急騰翌日 ドル円売り' if pc.get(r.date,0)>1.9 else 'G9 条件不明'
    return 'G2 米祝日の翌日 ドル円買い' if r.date in aft else 'G4 月末3日前 ドル円買い' if r.date in T3 else 'G5 ナスダック急落翌日 ドル円買い' if pc.get(r.date,0)<-1.9 else 'G9 条件不明'
x['strategy']=x.apply(g,axis=1); x.loc[(x.pair=='AUD/USD')&(x.dir=='buy')&x.r.between(.4,.5),'strategy']='G6 米祝日 豪ドル米ドル買い'
a=pd.read_csv('work/trades.csv'); a=a.merge(x[['no','strategy','r','pips']],on='no',how='left').rename(columns={'r':'lot_per_1M_yen','pips':'pips_approx','pl':'pl_jpy'}); a['lot_per_1M_yen']=a.lot_per_1M_yen.round(3);a['pips_approx']=a.pips_approx.round(1)
a.to_csv(O+'trades_617.csv',index=False,encoding='utf-8-sig')
t=a.groupby('strategy').agg(n=('pl_jpy','size'),win=('pl_jpy',lambda v:round((v>0).mean()*100)),pl=('pl_jpy','sum')); print(t.to_string()); print(len(a),a.strategy.isna().sum(),a.date.nunique())
import pickle; R=pickle.load(open('work/bt.pkl','rb')); pd.concat([q.assign(rule=k) for k,q in R.items()])[['rule','d','gross','net']].round(2).to_csv(O+'backtest_2012_2026.csv',index=False,encoding='utf-8-sig')
