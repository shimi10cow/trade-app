import pandas as pd,numpy as np,json,datetime as dt,html
S=pd.read_pickle('long_tr.pkl').sort_values(['date','s','pair']); S['y']=[d.year for d in S.date]; S['pl']=S.pl/1e4
import subprocess
W='月火水木金'; JP={'USD/JPY':'ドル円','EUR/USD':'ユーロドル','GBP/USD':'ポンドドル','AUD/USD':'豪ドル米ドル','USD/CHF':'ドルフラン','EUR/JPY':'ユーロ円','GBP/JPY':'ポンド円','EUR/GBP':'ユーロポンド','EUR/AUD':'ユーロ豪ドル','NASDAQ100':'NASDAQ'}
RULE=dict(A='五十日(10・15・20・25日)の前夜23:05に買い → 9:50に決済。月曜は7:10頃から',A2='月末3営業日以内の水曜に買い。ロンドン9:00 → 21:00',A3='金曜で、次の月か火が5の倍数日、かつ5日前より下落していたら買い。9:30 → 9:55',A4='A3の年末版。12/16〜年末の五十日以外で、5営業日前より下落していたら買い。9:30 → 9:55',B='20日・25日・月末に売り。9:55 → 15:00。損切り40pips',C='8日以降の金曜(最終金曜を除く)に売り。NY 1:00 → 7:00',D='月末最終営業日。NASDAQが月間プラスならドル売り、マイナスならドル買い。ロンドン10:00 → 16:00',E='月末2営業日前(金曜は休み)に売り。22:00 → 翌10:00',F='月末3営業日前、12/15〜年末、NASDAQが20日間の最安値の翌日に売り。ロンドン15:00 → 16:00',G1='日本・米国の祝日に売り。8:00 → 11:00',G2='米国の祝日の翌営業日に買い。18:00 → 22:00',G3='最終金曜に売り。10:00 → 12:00',G4='月末3営業日前に買い。18:30 → 21:00',G5='前日のNASDAQが1.5σ以上動いたら逆張り。8:30 → 12:30',G6='米国の祝日に買い。8:00 → 13:00',H='前日のNASDAQが2σ以上動いたら逆張り。為替は8:00 → 翌5:00、NASDAQは約1日',J='前日にポンドが弱かったら売り。NY 0:00 → 3:00',K1='3日間で円が強かったら買い(月〜木)。NY 11:00 → 23:00',K2='3日間でユーロが強かったら売り。NY 1:00 → 7:00',L='25日以降でNASDAQが20日間の最高値なら買い。ロンドン9:00 → 17:00',N='NASDAQが5日で5.1%以上下落したら売り。ロンドン15:00 → 16:00',N2='月末最終営業日、NASDAQが月間プラスの月だけドル売り。ロンドン14:00 → 16:00',O='木・金で、前日にユーロドルが大きく下落していたら売り。17:00 → 21:00',S='3時間でATRの0.9倍以上動いたら順張り(火〜木、ロンドン8:00〜15:00)。6時間後かNY 15:00に決済')
near={'S','H','J','L','N','N2'}
def dd(x):
    d=x.groupby('date').pl.sum(); e=d.cumsum(); pk=e.cummax().clip(lower=0); u=pk-e
    if u.max()<=0: return 0,None,None,None
    t=u.idxmax(); before=e[:t]; top=before.idxmax() if before.max()>0 else d.index[0]; lvl=max(before.max(),0); a=e[t:]; r=a[a>=lvl]; return round(float(u.max()),1),str(top),str(t),str(r.index[0]) if len(r) else None
def under(x):
    d=x.groupby('date').pl.sum().cumsum(); best=0; pk=0; st=d.index[0]; m=(0,None,None)
    for k,v in d.items():
        if v>=pk: 
            pk=v; st=k
        elif (k-st).days>m[0]: m=((k-st).days,str(st),str(k))
    return m
def streak(v):
    b=c=0
    for z in v:
        c=c+1 if z<=0 else 0; b=max(b,c)
    return b
f=lambda x,n=1:None if x is None or x!=x or abs(x)==np.inf else round(float(x),n)
def basic(g):
    w=g.pl; fx=g[g.pair!='NASDAQ100']; L=-w[w<0].sum(); return dict(n=len(g),win=f((w>0).mean()*100),pf=f(w[w>0].sum()/L,2) if L>0 else None,pl=f(w.sum()),pips=f(fx.net.mean()) if len(fx) else None)
YR=list(range(2011,2027))
def ea(n,g):
    w=g.pl; o=basic(g); m,top,bot,rec=dd(g); uw=under(g); dy=g.groupby('date').pl.sum(); mo=dy.groupby([d.strftime('%Y-%m') for d in dy.index]).sum(); yy=g.groupby('y').pl.sum().reindex(YR).fillna(0)
    rs=w.sort_values(ascending=False); k=max(1,int(len(g)*.05)); r3=[f(yy.loc[a:a+2].sum()) for a in range(2011,2025)]
    ys=[]
    for y in YR:
        q=g[g.y==y]; ys.append(dict(y=y,n=0,pl=0) if not len(q) else dict(y=y,**basic(q),dd=dd(q)[0],worst=f(q.pl.min())))
    cum=dy.cumsum(); eq=[[str(a),f(b,2)] for a,b in cum.items()]
    if len(eq)>420: st=len(eq)/420; eq=[eq[int(i*st)] for i in range(420)]+[eq[-1]]
    grp=lambda key,name:[dict(k=name(a),**basic(q),ddv=dd(q)[0]) for a,q in g.groupby(key)]
    wd=g.assign(w=[d.weekday() for d in g.date]); mn=g.assign(m=[d.month for d in g.date])
    return dict(id=n,rule=RULE[n],near=n in near,pairs='・'.join(JP[p] for p in g.pair.unique()),**o,avg=f(w.mean(),2),aw=f(w[w>0].mean(),2),al=f(w[w<0].mean(),2),best=f(w.max()),bestd=str(g.date[w.idxmax()]),worst=f(w.min()),worstd=str(g.date[w.idxmin()]),dd=m,ddt=top,ddb=bot,ddr=rec,uw=uw[0],uwa=uw[1],uwb=uw[2],ls=streak(dy),pos=int((yy>0).sum()),ny=int((g.groupby('y').size()>0).sum()),wy=int(yy.idxmin()),wyv=f(yy.min()),wm=f(mo.min()),wmd=mo.idxmin(),peryear=f(yy.mean()),rdd=f(yy.mean()/m if m else None,2),ex5=f(rs.iloc[k:].sum()),c2=f(((g.gross-2*g.cost)*g.ypp).sum()/1e4),p1=f(yy.loc[2011:2018].sum()),p2=f(yy.loc[2019:2024].sum()),p3=f(yy.loc[2025:].sum()),pf1=basic(g[g.y<2019])['pf'],pf2=basic(g[(g.y>2018)&(g.y<2025)])['pf'],pf3=basic(g[g.y>2024])['pf'],p5=f(yy.loc[2022:].sum()),r3=min(r3),years=ys,eq=eq,bp=grp('pair',lambda x:JP[x]),bd=grp('dir',lambda x:{'buy':'買い','sell':'売り'}[x]),bw=[dict(k=W[a],**basic(q)) for a,q in wd.groupby('w')],bm=[dict(k=f'{a}月',**basic(q)) for a,q in mn.groupby('m')])
D={n:ea(n,g) for n,g in S.groupby('s')}
P=S.pivot_table(index='date',columns='s',values='pl',aggfunc='sum').fillna(0); allg=S.copy(); RULE['ALL']='24個を全部同時に動かした場合'; T=ea('ALL',allg); T['pairs']='全ペア'; T['ls']=streak(P.sum(axis=1)); mo=P.copy(); mo.index=pd.to_datetime(mo.index); C=mo.resample('ME').sum().corr()
base=T['dd']; tot=T['pl']
for n in D:
    r=S[S.s!=n]; a=dd(r)[0]; D[n]['wo_dd']=a; c=C[n].drop(n).sort_values(key=abs,ascending=False); D[n]['cor']=[[k,f(v,2)] for k,v in c.items() if abs(v)>=.25][:4]
order=sorted(D,key=lambda k:-D[k]['pl']); import collections
ix={d:i for i,d in enumerate(P.index)}; day={k:[[ix[d],round(float(v),3)] for d,v in P[k][P[k]!=0].items()] for k in order}
json.dump(dict(dates=[str(d) for d in P.index],day=day,cm={a:{b:round(float(C.loc[a,b]),2) for b in order} for a in order},T=T,E=[D[k] for k in order],YR=YR),open('rep.json','w'),ensure_ascii=False)
rows=[]
for k in order:
    for y in D[k]['years']: rows.append({'記号':k,'年':y['y'],'件数':y['n'],'勝率%':y.get('win'),'PF':y.get('pf'),'損益(万円)':y['pl'],'平均pips':y.get('pips'),'その年の最大DD(万円)':y.get('dd'),'最悪の1件(万円)':y.get('worst')})
pd.DataFrame(rows).to_csv('/home/user/fx_trade_analysis/ea_yearly.csv',index=False,encoding='utf-8-sig')
for k in order: d=D[k]; print(k,{x:d[x] for x in('n','win','pf','pl','dd','ddt','ddb','ddr','uw','uwa','uwb','ls','pos','ny','wy','wyv','wm','rdd','ex5','p1','p2','p3','p5','r3','wo_dd','cor','best','worst')})
print({x:T[x] for x in('n','win','pf','pl','dd','ddt','ddb','ddr','uw','ls','wm','wmd','worst','rdd')})
