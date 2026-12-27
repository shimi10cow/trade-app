import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('cs.py').read().split("gx_=gb((5")[0]); 
FDsrc=open('cs.py').read(); i=FDsrc.index("L=lambda p"); j=FDsrc.index("FE=[x for v in CF"); exec(FDsrc[i:j])
FD={n:s for v in CF.values() for n,s in v}
A=pd.read_pickle('w25/final.pkl'); A['date']=[d for d in A.date]
Lc=dt.date(2026,12,24); fake={dt.date(2025,1,9),dt.date(2025,4,18),dt.date(2026,4,3)}; us=set(USH)-fake
aft2={next(x for x in C if x>d) for d in us if any(x>d for x in C)}
bankM={k:[d for d in v if d not in bank] for k,v in bd.items()}; bt=lambda k:{v[-k] for v in bankM.values() if len(v)>5}
def bk(q): # bank business day on/before
    o=set()
    for y,m in YM:
        d=dt.date(y,m,q)
        while d.weekday()>4 or d in bank or d not in C:
            d-=dt.timedelta(1)
            if d<C[0]: break
        o.add(d)
    return o
gA=gb((10,15,20,25))|{dt.date(2025,5,2),dt.date(2026,5,1)}
NQ=DX['NASDAQ100'].c; r1=NQ.pct_change(); zq=(r1/r1.rolling(60).std().shift(1)).shift(1); u5=(DX[UJ].c.pct_change(5)*100).shift(1); n5=(NQ.pct_change(5)*100).shift(1); n1=r1.shift(1)
def up(d): k=[x for x in NQ.index if (x.year,x.month)<(d.year,d.month)][-1]; return NQ[NQ.index<d].iloc[-1]>NQ[k]
R_=collections.defaultdict(set); add=lambda k,d,*q:[R_[k].add((d,p,s)) for p,s in q]
E,G,Au,CH,EG,EJ='EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/GBP','EUR/JPY'; b_,s_='buy','sell'
a2={d for k in YM for d in [x for x in bd[k] if x not in USH][-3:] if d.weekday()==2}
Sx=FD['GBP強さ[4通貨]ペア別z平均 1d σ60'],FD['JPY強さ[5通貨CHF抜] 3d/σ60'],FD['EUR強さ[5通貨CHF抜]ペア別z平均 3d σ60'],FD['USD強さ[4通貨]ペア別z平均 1d σ60']
for d in C:
    if d>Lc: continue
    w=d.weekday(); v=lambda s:s.get(d,0) if d<=L1 else 0
    if d in gA: add('A',d,(UJ,b_))
    elif d in a2: add('A2',d,(UJ,b_))
    elif w==4 and any((d+dt.timedelta(k)).day%5==0 for k in(3,4)) and v(u5)<0: add('A3',d,(UJ,b_))
    if d in bk(20)|bk(25)|bt(1): add('B',d,(UJ,s_))
    if d in fri: add('C',d,(E,s_),(G,s_))
    if d in T(-1) and d<=L1:
        x,y=(b_,s_) if up(d) else (s_,b_); add('D',d,(G,x),(Au,x),(CH,y))
        if up(d): add('N2',d,(G,b_),(Au,b_),(CH,s_),(EG,s_))
    if d in T(-2) and w!=4: add('E',d,(CH,s_))
    if d in bank|us: add('G1',d,(UJ,s_))
    if d in aft2: add('G2',d,(UJ,b_))
    if d in lastFri: add('G3',d,(UJ,s_))
    if d in bt(3): add('G4',d,(UJ,b_))
    if d in us: add('G6',d,(Au,b_))
    q=v(zq)
    if q>=1.45 and d not in bank|us|lastFri: add('G5',d,(UJ,s_))
    if q<=-1.45 and d not in aft2|bank|us|gb((10,15,20,25))|T(-1): add('G5',d,(UJ,b_))
    if abs(q)>=2.0: x=s_ if q>0 else b_; add('H',d,('NASDAQ100',x),*(() if w==4 else ((UJ,x),(CH,x))))
    if d in T(-3): add('F',d,(E,s_),(G,s_))
    elif d.month==12 and d.day>=15: add('F',d,(E,s_),(G,s_))
    elif v(nzc)<=-1.5 and v(n1)<0: add('F',d,(E,s_),(G,s_),(Au,s_))
    elif w in(3,4) and v(Sx[3])>=1.45: add('F',d,(E,s_))
    if v(Sx[0])<=-.82: add('J',d,(G,s_))
    if w<4 and v(Sx[1])>=1.26: add('K1',d,(EJ,b_))
    if v(Sx[2])>=.99: add('K2',d,(EJ,s_))
    if d.day>=25 and v(nzc)>=1.5: add('L',d,('GBP/JPY',b_))
    if v(n5)<=-5.5: add('N',d,(G,s_),(Au,s_))
O=pickle.load(open('w25g/pred_all.pkl','rb')); R_['S']={(d,p,s) for d,p,s,k in O if k=='S'}
mkt=set('D N2 G5 H F J K1 K2 L N S A3 M A4'.split()); tot=A.pl.sum(); out=[]
for n,g in A.groupby('strategy'):
    lim=L1 if n in mkt else Lc; f={x for x in R_[n] if x[0]<=lim}; gg=g[g.date<=lim]; a={(r.date,r.pair,r.dir) for r in gg.itertuples()}
    t=g[g['時刻照合']!='']; ok=(t['時刻照合']!='不一致'); m=g[g['照合差'].notna()&g.pips.notna()]; mod=(m.pips+m['照合差'])
    pl_=m.pl.sum(); rep=((mod-2.3)*m.pl/m.pips.where(m.pips.abs()>.05)).sum()
    lots=g.groupby('pair').r.median().round(3).to_dict(); sp=(g.r/g.groupby('pair').r.transform('median')-1).abs().quantile(.9)
    out.append(dict(記号=n,取引=len(g),損益万=round(g.pl.sum()/1e4,1),割合=round(g.pl.sum()/tot*100,1),発火=len(f),的中=len(f&a),空振り=len(f-a),実際=len(a),条件外=len(a-f),時刻=f'{ok.sum()}/{len(ok)}',時刻率=round(ok.mean()*100) if len(ok) else None,再現万=round(rep/1e4,1),同対象の実損益万=round(pl_/1e4,1),ロット=lots,ロットぶれ=round(sp*100,1)))
    print(n,'空振り',[S_(d)+p[:3]+p[4:]+s[0] for d,p,s in sorted(f-a)][:9],'条件外',[S_(d)+p[:3]+p[4:]+s[0] for d,p,s in sorted(a-f)][:9])
T_=pd.DataFrame(out).sort_values('損益万',ascending=False); T_.to_pickle('w25/score.pkl'); pd.set_option('display.width',260); print(T_.to_string())
