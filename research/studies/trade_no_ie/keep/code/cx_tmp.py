import sfin
from s1 import *; from chk0 import R,mdl
L_=dt.date(2026,12,10); F=pd.read_pickle('w25/F.pkl'); Fk={(a,b,c):h for a,b,c,h in zip(F.d,F.p,F.s,F.h)}
c=DY['NASDAQ100'].c; na=(c.diff()/tr('NASDAQ100').rolling(14).mean()).shift(1)
A['照合差']=np.nan
A.loc[(A.strategy=='A3')&A.date.isin([dt.date(2025,5,2),dt.date(2026,5,1)]),'strategy']='A'
R['A3']=R['A4']=('JST',570,595)
A.loc[(A.strategy=='N2')&(A.pair=='GBP/USD')&(A.dir=='sell'),'strategy']='N'
A.loc[(A.strategy=='A4')&(A.date==dt.date(2025,12,31)),'strategy']='A2'
A.loc[(A.date==dt.date(2026,12,24))&(A.pair=='USD/JPY')&(A.dir=='buy'),'strategy']='A4'
A.loc[(A.date==dt.date(2025,4,7))&(A.pair=='USD/CHF')&(A.lot==.12),'strategy']='H'
_u=(A.pair=='USD/JPY')&(A.dir=='buy')&(A.r>.55)
A.loc[_u&A.date.isin([dt.date(2025,4,25),dt.date(2026,4,27)]),'strategy']='G4'
A.loc[_u&(A.date==dt.date(2025,12,26))&(A.pips<0),'strategy']='G4'
A.loc[_u&(((A.date==dt.date(2025,3,27))&(A.pips<-40))|((A.date==dt.date(2026,3,27))&(A.pips<-10))),'strategy']='G5'
A.loc[(A.pair=='USD/JPY')&(A.dir=='sell')&(A.r>.55)&(A.date==dt.date(2025,12,31)),'strategy']='G1'
A.loc[(A.pair=='USD/JPY')&(A.dir=='sell')&(A.r>.55)&(A.date==dt.date(2025,4,25)),'strategy']='G3'
_d=pickle.load(open('w25/dx.pkl','rb'))['NASDAQ100'].c.pct_change(); z60=(_d/_d.rolling(60).std()).shift(1)
SHIFT=lambda d:60 if dt.date(2025,3,10)<=d<=dt.date(2025,3,28) or dt.date(2026,3,9)<=d<=dt.date(2026,3,27) else 0
_m=mdl
def mdl(y,tz,a,b):
    o=np.full(len(y),np.nan); w=o.copy(); k=np.array([SHIFT(d)>0 and tz!='NY' for d in y.date],bool)
    for q,sh in((~k,0),(k,60)):
        if q.any(): o[q],w[q]=_m(y[q],tz,a+sh,b+sh)
    return o,w
A.loc[(A.strategy=='M')&A.date.isin([dt.date(2025,1,28),dt.date(2025,3,11)]),'strategy']='H'
A.loc[(A.date==dt.date(2025,7,31))&(((A.pair=='EUR/USD')&(A.lot==.19))|((A.pair=='USD/CHF')&(A.lot==.22))),'strategy']='M'
_i=A.index[(A.date==dt.date(2025,3,31))&(A.pair=='USD/CHF')&(A.lot==.11)]; _y=A.loc[_i]; A.loc[_i[int(np.argmin(np.abs(mdl(_y,*R['H'])[0]-_y.pips.values-2.3)))],'strategy']='H'
for (_d1,_p1,_s1),_g in A[A.strategy.isin(['D','N2'])&A.pips.notna()&(A.date<=L_)].groupby(['date','pair','dir']):
    if len(_g)!=2 or _g.r.max()-_g.r.min()>.012: continue   # same-size twins: tell 10:00 from 14:00 entry by price
    _e={n:np.abs(mdl(_g,*R[n])[0]-_g.pips.values-2.3) for n in('D','N2')}; _k=_e['D'][0]+_e['N2'][1]<=_e['D'][1]+_e['N2'][0]
    A.loc[_g.index,'strategy']=['D','N2'] if _k else ['N2','D']
A.loc[(A.strategy=='N2')&(A.pair=='AUD/USD')&(A.dir=='sell')&(A.date==dt.date(2025,2,28)),'strategy']='N'
A.loc[(A.date==dt.date(2026,7,31))&(A.pair=='USD/JPY')&(A.dir=='sell')&(A.lot==3.54)&(A.pips>0),'strategy']='G3'
_f=A[A.strategy=='F']; _o=set(_f[_f.pair=='EUR/USD'].date)-set(_f[_f.pair!='EUR/USD'].date); A.loc[(A.strategy=='F')&A.date.isin(_o),'strategy']='O'; R['O']=('JST',1020,1260)
_rf={'USD/JPY':157.8,'EUR/JPY':185.8}
for n,(tz,a,b) in R.items():
    if n=='S': continue
    y=A[(A.strategy==n)&A.pips.notna()&(A.date<=L_)&(A.pair!='NASDAQ100')]; o,_=mdl(y,tz,a,b)
    if n=='A': k=np.array([d.weekday()==0 for d in y.date]); o[k]=mdl(y[k],'JST',430,590)[0]
    if n not in('C','D','H','S'): o=o*np.array([DY[p].c.asof(d)/_rf[p] if p in _rf else 1. for p,d in zip(y.pair,y.date)])
    A.loc[y.index,'照合差']=o-y.pips.values
ent={}
for i,r in A[(A.strategy=='S')&A.pips.notna()&(A.date<=L_)].iterrows():
    if r.date not in days: continue
    q=days.index(r.date); v=V[r.pair][q]; s=1 if r.dir=='buy' else -1; h=Fk.get((r.date,r.pair,r.dir)); 
    k_=(r.date,r.pair,r.dir)
    if k_ in sfin.BEST: h=sfin.BEST[k_][0]; A.loc[i,'照合差']=sfin.trade(k_,h)-r.pips; ent[i]=h
def ok(r):
    if r['照合差']!=r['照合差']: return ''
    return '一致' if -1.5<r['照合差']<max(5.5,.13*abs(r.pips)+2.5) else '不一致'
A.to_pickle('/tmp/claude-0/s/252271532837/scratchpad/cx_OANDA.pkl');raise SystemExit
A['時刻照合']=A.apply(ok,axis=1); A['entry_JST_S']=pd.Series(ent)
A.loc[(A.strategy=='B')&(A['時刻照合']=='不一致')&A.pips.between(-45,-38),'時刻照合']='一致(損切り約40pips)'
name=dict(O='ドル急伸の翌日のユーロ売り 17-21時',A='五十日の仲値買い',A2='最終水曜のドル円買い',A3='5の倍数日前の金曜 仲値買い',A4='12月後半の仲値買い',B='20・25日/月末の仲値後売り',C='金曜の欧州時間ドル買い',D='月末リバランス10-16時',N2='月末リバランス14-16時',E='月末2営業日前のフラン買い',F='ロンドンフィックス前のドル買い',N='株急落時のフィックス売り(小ロット)',G1='祝日のドル円売り',G2='米祝日翌日のドル円買い',G3='最終金曜のドル円売り',G4='月末3日前のドル円買い',G5='前日NASDAQ大変動の逆張り(ドル円)',G6='米祝日の豪ドル買い',H='前日NASDAQ±2σの逆張りセット',J='ポンド下落翌日の売り',K1='円高が進んだ後のユーロ円買い',K2='ユーロ上昇後のユーロ円売り',L='月末・株高時のポンド円買い',M='ユーロ下落翌日のドル買い小ロット',S='3時間急変の順張りバスケット')
ra={**{k:'ほぼ特定' for k in 'S H L N N2 J'.split()},**{k:'完全に特定' for k in 'A A2 A3 B C D E F G1 G2 G3 G4 G6 K2 K1 O G5 A4'.split()},**{k:'未解明' for k in('M',)}}
A['name']=A.strategy.map(name); A['rank']=A.strategy.map(ra).fillna('画面に写っていない')
def why(r):
    n=r.strategy
    if n=='M': return '時刻が見つからない'
    if n=='G5' and not ((r.dir=='sell')*2-1)*z60.get(r.date,0)>=1.44: return f'前日NASDAQの動きが基準未満({z60.get(r.date,0):+.2f}σ)なのに入っている'
    if n=='S' and (r.date,r.pair,r.dir) not in sfin.BEST and r.date<=L_: return '3時間急変の基準にわずかに届かないのに入っている'
    if r['時刻照合']=='不一致': return '推定した時刻の値幅と合わない(損切り・利確の可能性)'
    if n[0]=='?': return '画面に写っていない'
    return ''
A['要確認']=A.apply(why,axis=1)
# marker completion for single unseen
nk=collections.defaultdict(list); [nk[d].append((p,s)) for d,p,s in new]
for i,r in A[A.strategy.str[0]=='?'].iterrows():
    if r.date in nk and (A[A.strategy.str[0]=='?'].date==r.date).sum()==1 and len(nk[r.date])==1: A.loc[i,['pair','dir']]=nk[r.date][0]; A.loc[i,'要確認']='画面に写っていない(ペアと方向はチャートの矢印から)'
O='/home/user/fx_trade_analysis/'
cols=[q for q in('no','date','pair','dir','lot','pl','pips','strategy','name','rank','時刻照合','要確認') if q in A]; Z=A[['yr']+cols].copy(); Z['pips']=Z.pips.round(1); Z.to_csv(O+'trades_2025_2026_labeled.csv',index=False,encoding='utf-8-sig'); U=Z[Z['要確認']!='']; U.to_csv(O+'unresolved_for_review.csv',index=False,encoding='utf-8-sig')
t=A.groupby(['rank','yr']).agg(n=('pl','size'),pl=('pl','sum')).unstack(); print(t.to_string()); print(len(A),len(U)); print(U.groupby('要確認' ).size().sort_values().tail(12)); print(U[U['要確認'].str.contains('NASDAQ|3時間')][['date','pair','dir','pips','要確認']].to_string())
g=A[A['時刻照合']!='']; print(g.groupby(['strategy','yr'])['時刻照合'].agg(lambda x:f"{(x!='不一致').sum()}/{len(x)}").unstack().to_string())
print(A[A.strategy.isin(name)].groupby('strategy').pl.agg(['size','sum']).assign(name=lambda x:x.index.map(name)).sort_values('sum').to_string())
def cov(n,X,Rr):
    for y in(2025,2026): r={d for d in Rr&set(C) if d.year==y and not GAP(d) and d<=dt.date(2026,12,17)}; x={d for d in X if d.year==y and not GAP(d)}; print(n,y,'rule',len(r),'hit',len(r&x),'none',[S_(d) for d in sorted(r-x)])
cov('G2',D(UJ,'buy',.6,.72),aft); cov('G3',D(UJ,'sell',.6,.72),lastFri); cov('G4',D(UJ,'buy',.6,.72),T(-3)); cov('G1jp',D(UJ,'sell',.6,.72),JPH); cov('G1us',D(UJ,'sell',.6,.72),set(USH)); cov('F T-3 EUR',D('EUR/USD','sell',.23,.36),T(-3)); cov('N2',D('GBP/USD','buy',.04,.0785),T(-1))
