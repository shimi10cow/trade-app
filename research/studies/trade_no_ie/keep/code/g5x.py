import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cl import *
    import trig
    from s1 import px
DX=pd.read_pickle('w25/dx.pkl'); q=DX['NASDAQ100'].c; r=q.pct_change(); lag=lambda s:{x:s[s.index<x].iloc[-1] for x in C}
z17=lag(r/r.rolling(60).std().shift(1)); q6=cser('NASDAQ100','America/New_York',16); q6=q6[[x.date() not in set(trig.USH) or x.date()==dt.date(2025,1,9) for x in q6.index]]; r6=q6.pct_change(); q6.index=[x.date() for x in q6.index]; r6.index=q6.index; z16=lag(r6/r6.rolling(60,min_periods=20).std().shift(1)); p17=lag(r*100); p16=lag(r6*100)
uj=DX['USD/JPY'].c; u1=lag(uj.pct_change()*100); u5=lag(uj.pct_change(5)*100); us=lag((uj/uj.rolling(20).mean()-1)*100); u200=lag((uj/uj.rolling(100).mean()-1)*100)
G=A[A.strategy=='G5']; act={(x.date):x.dir for x in G.itertuples()}; st={}; [st.setdefault(x.date,[]).append(x.strategy+('' if x.pair!='USD/JPY' else ('买' if x.dir=='buy' else '売'))) for x in A.itertuples() if x.strategy!='G5']
P=px('USD/JPY',C,'JST',np.array([360,480,510])); rows=[]
for i,x in enumerate(C):
    if z17[x]<=-1.35 or z17[x]>=1.35 or x in act: rows.append((str(x)[2:],'月火水木金'[x.weekday()],act.get(x,'-'),round(z17[x],2),round(z16[x],2),round(p17[x],2),round(p16[x],2),round(u1[x],2),round(u5[x],2),round(us[x],2),round(u200[x],1),round(float(P[i,2]-P[i,0]),0),' '.join(sorted(set(st.get(x,[]))))))
T=pd.DataFrame(rows,columns='日 曜 G5 z17 z16 %17 %16 円1日 円5日 円SMA20 円SMA100 朝の動き ほか'.split()); pd.set_option('display.width',250); print('買い側'); print(T[(T.z17<0)|(T.G5=='buy')].to_string()); print('売り側'); print(T[(T.z17>0)&(T.G5!='buy')].to_string())
g=G[G.date.isin([dt.date(2025,4,3),dt.date(2026,7,31)])]; print(g[['date','dir','lot','r','pips','照合差','時刻照合']].to_string())
