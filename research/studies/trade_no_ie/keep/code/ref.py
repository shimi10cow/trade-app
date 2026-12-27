from c3 import *; import warnings; warnings.simplefilter('ignore')
A=pickle.load(open('w25/lab.pkl','rb')); from chk0 import R,mdl
R['A3']=('JST',570,595); L_=dt.date(2026,12,10)
mm=lambda d:(dt.date(2025,3,10)<=d<=dt.date(2025,3,28)) or (dt.date(2026,3,9)<=d<=dt.date(2026,3,27)) or (dt.date(2025,10,27)<=d<=dt.date(2025,10,31)) or (dt.date(2026,10,26)<=d<=dt.date(2026,10,30))
per=lambda d:'25春' if d<dt.date(2025,4,1) else '25秋' if d.year==2025 else '26春' if d.month==3 else '26秋'
tot=collections.Counter()
print('== clock shift in US/EU DST mismatch weeks (error<2.5 after cost)')
for s,(tz,a,b) in R.items():
    if s=='S': continue
    y=A[(A.strategy==s)&A.pips.notna()&(A.pair!='NASDAQ100')]; y=y[[mm(d) for d in y.date]]
    if s=='A': y=y[[d.weekday()!=0 for d in y.date]]
    if not len(y): continue
    c=np.where(y.pair.str.contains('GBP/JPY|EUR/JPY'),3.2,2.1); line=[]
    for sh in(-60,0,60):
        e=mdl(y,tz,a+sh,b+sh)[0]-y.pips.values-c; ok=np.abs(e)<2.5
        for d,o in zip(y.date,ok): tot[(('JST' if tz=='JST' else 'NY/LDN'),per(d),sh,'hit')]+=o; tot[(('JST' if tz=='JST' else 'NY/LDN'),per(d),sh,'n')]+=1
        line.append(f'{sh:+d}:{ok.sum()}/{len(y)}')
    print(s,tz,line)
for k in sorted({x[:3] for x in tot}): print(k,tot[k+('hit',)],'/',tot[k+('n',)])
# A2 rule
print('== A2: every last Wednesday'); bdh={k:[d for d in v if d not in USH] for k,v in bd.items()}
B=A[(A.pair=='USD/JPY')&(A.dir=='buy')&A.r.between(.29,.36)]; cnt=B.groupby('date').size(); gx=gb((10,15,20,25))
for k in YM:
    d=max(x for x in bd[k] if x.weekday()==2); print(S_(d),'T-',len(bdh[k])-bdh[k].index(d) if d in bdh[k] else '-','T(W)',len(bd[k])-bd[k].index(d),'gotobi' if d in gx else '','buys',int(cnt.get(d,0)),end=' ; ')
# G5 % vs ATR, month-end exclusion
n=DY['NASDAQ100'].c; na=(n.pct_change()*100).shift(1); G=A[A.strategy=='G5']; J=A[(A.pair=='USD/JPY')&A.r.between(.6,.72)]; allj={(d,s) for d,s in zip(J.date,J.dir)}
UN=lambda d:dt.date(2025,4,1)<=d<=dt.date(2025,4,7); days=[d for d in C if d<=L_ and not UN(d)]
print('\n== G5'); 
for th in(1.6,1.7,1.75,1.8,1.9,2.0):
    for me in(0,1):
        f=[(d,'sell' if na[d]>0 else 'buy') for d in days if abs(na.get(d,0))>=th and not(me and d in T(-1))]; h=[x for x in f if x in allj]; print(th,'月末除外' if me else '',len(h),'/',len(f),'G5拾い',sum((d,s) in set(f) for d,s in zip(G.date,G.dir)),'/',len(G),'miss',[S_(d)+s[0]+f'{na[d]:.1f}' for d,s in f if (d,s) not in allj][:16] if th in(1.7,1.8) and me else '')
print('G5 unexplained @1.7',[(S_(d),s,round(na.get(d,0),2)) for d,s in zip(G.date,G.dir) if not(abs(na.get(d,0))>=1.7 and (na[d]>0)==(s=='sell'))])
# F3 refinement
z=((n-n.rolling(20).mean())/n.rolling(20).std()).shift(1); D_=DY['NASDAQ100']; cp=((D_.c-D_.l)/(D_.h-D_.l)).shift(1); body=((D_.c-D_.o)/D_.o*100).shift(1)
X={p:set(A[(A.strategy=='F')&(A.pair==p)].date) for p in('EUR/USD','GBP/USD','AUD/USD')}; X3=X['AUD/USD']; el=[d for d in days if d not in T(-3) and not(d.month==12 and d.day>=15)]
print('\n== F③ (AUD as marker)'); 
for zt in(-1.3,-1.4,-1.5,-1.6):
    for nm,c in(('なし',lambda d:1),('前日<=0',lambda d:na[d]<=0),('前日<=0.15',lambda d:na[d]<=.15),('終値<.6',lambda d:cp[d]<=.6),('陰線',lambda d:body[d]<=0)):
        for me in(0,1):
            f=[d for d in el if z.get(d,0)<=zt and c(d) and not(me and d in T(-1))]; print(zt,nm,me,'aud',sum(d in X3 for d in f),'/',len(f),'of',len([d for d in X3 if d in el]),end=' | ')
    print()
f=[d for d in el if z.get(d,0)<=-1.3]; print([(S_(d),round(z[d],2),round(na[d],2),round(cp[d],2),'●' if d in X3 else '-', 'ME' if d in T(-1) else '') for d in f])
