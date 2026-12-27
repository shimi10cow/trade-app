from trig import *
def job2(a):
    n,p,s,(l,h),days,lo,hi,step=a; y=A[(A.pair==p)&(A.dir==s)&(A.r>=l)&(A.r<h)&A.pips.notna()&(A.date<=dt.date(2026,12,10))]
    if days is not None: y=y[y.date.isin(days)]
    if len(y)<3: return n,len(y),None
    o,left=solve(y,p,lo=lo,hi=hi,step=step,tol=1.2,rounds=2); return n,len(y),[q[:8] for q in o],[S_(d) for d in left][:8]
G=gb((10,15,20,25)); a31=(.29,.36); a63=(.6,.72); ab=D(UJ,'buy',*a31); mond={d for d in C if d.weekday()==0}; afh={d for d in C if (d-dt.timedelta(1)) in JPH or (d-dt.timedelta(1)) in USH}
lw={max(d for d in bd[k] if d.weekday()==2) for k in YM}; ye={d for d in C if d.month==12 and d.day>=16}-G
Q=[('A 五十日(月曜以外)',UJ,'buy',a31,G-mond-ye,-120,660,5),('A 五十日(月曜)',UJ,'buy',a31,(G&mond)-ye,-120,660,5),('A2 最終水曜',UJ,'buy',a31,lw-G-ye,-600,1800,15),('A3 金曜その他',UJ,'buy',a31,{d for d in ab if d.weekday()==4}-G-ye,-600,1800,15),('A4 年末',UJ,'buy',a31,ye,-600,1800,15),
('B 20/25日',UJ,'sell',a31,gb((20,25)),420,960,5),('B 月末',UJ,'sell',a31,T(-1),420,1500,5),
('G1 日本祝日',UJ,'sell',a63,JPH-USH,420,900,5),('G1u 米祝日',UJ,'sell',a63,USH,0,1800,15),('G2 米祝日翌日',UJ,'buy',a63,aft,900,1500,5),('G3 最終金曜',UJ,'sell',a63,lastFri,480,900,5),('G4 月末3日前',UJ,'buy',a63,T(-3),900,1500,5),
('H ドル円買',UJ,'buy',(.08,.112),None,300,1900,15),('H ドル円売',UJ,'sell',(.08,.112),None,300,1900,15),('H フラン買',"USD/CHF",'buy',(.0785,.112),D('NASDAQ100','buy',.1,.3),0,1900,15),('H フラン売',"USD/CHF",'sell',(.0785,.112),D('NASDAQ100','sell',.1,.3),0,1900,15),
('H NAS買',"NASDAQ100",'buy',(.1,.3),None,0,1900,15),('H NAS売',"NASDAQ100",'sell',(.1,.3),None,0,1900,15),
('K ユーロ円買',"EUR/JPY",'buy',(.112,.165),None,600,2000,15),('K ユーロ円売',"EUR/JPY",'sell',(.112,.165),None,600,1500,15),('L ポンド円買',"GBP/JPY",'buy',(.112,.165),None,780,1800,15),
('M ユロドル.07',"EUR/USD",'sell',(.04,.0785),None,360,1900,15),('M フラン.08',"USD/CHF",'buy',(.07,.0945),D('EUR/USD','sell',.04,.0785),360,1900,15),
('N2 月末 ポンド.05',"GBP/USD",'buy',(.04,.0785),None,1080,1560,5),('N2 月末 フラン',"USD/CHF",'sell',(.04,.0785),None,1080,1560,5),('N2 月末 豪ドル',"AUD/USD",'buy',(.0785,.112),T(-1),1080,1560,5),('N2 ユロポンド',"EUR/GBP",'sell',(.04,.0785),None,1080,1560,5),
('E フラン T-2',"USD/CHF",'sell',(.3,.36),None,1200,2160,5),('G6 豪ドル',"AUD/USD",'buy',(.4,.56),None,360,1200,5)]
if __name__=='__main__':
    with Pool(4) as P:
        for r in P.imap(job2,Q): print(r[0],'n',r[1]); [print('    ',*q) for q in (r[2] or [])]; print('     left',r[3] if len(r)>3 else '')
    print('年末 .31 buys',[S_(d) for d in sorted(ab&ye)]); print('GBPJPY',[S_(d) for d in sorted(D('GBP/JPY','buy',.112,.165))]); print('M',[S_(d) for d in sorted(D('EUR/USD','sell',.04,.0785))])
    n2=D('GBP/USD','buy',.04,.0785); print('N2 days',[S_(d) for d in sorted(n2)],'all buys-on-last',len(D('GBP/USD','buy',.0785,.112)))
    nc=DY['NASDAQ100'].c
    for k in YM[:23]:
        if k==(2025,3): continue
        d=bd[k][-1]; pm=[w for w in nc.index if (w.year,w.month)<k][-1]; pv=nc[nc.index<d].iloc[-1]; y=A[(A.date==d)&(A.pair=='USD/CHF')&(A.r>.085)&(A.r<.112)]; print(k,round((pv/nc[pm]-1)*100,1),y.dir.tolist(),'N2' if d in n2 else '',end=' ; ')
