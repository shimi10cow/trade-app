from n1 import *
DAYS5=(5,10,15,20,25,30)
def nxt(d):
    for k in(3,4):
        e=d+dt.timedelta(k)
        if e.day in DAYS5: return e
    return None
a3=set(A[A.strategy=='A3'].date); fr=[d for d in C if d.weekday()==4 and not GAP(d) and d<=dt.date(2026,12,18)]
G=gb((10,15,20,25)); c=DY[UJ].c; r5=lambda d:(c[c.index<d].iloc[-1]/c[c.index<d].iloc[-6]-1)*100; r1=lambda d:(c[c.index<d].iloc[-1]/c[c.index<d].iloc[-2]-1)*100; ma=lambda d,w:(c[c.index<d].iloc[-1]/c[c.index<d].iloc[-w:].mean()-1)*100
print('calendar: Fridays',len(fr),'with 5x Mon/Tue',sum(nxt(d) is not None for d in fr),'A3 in it',sum(nxt(d) is not None for d in a3),len(a3))
print('date traded nextdate(isHol) sameDayGotobi 5d 1d MA20 MA50')
for d in fr:
    if nxt(d): print(S_(d),'●' if d in a3 else '-',S_(nxt(d)),'HOL' if nxt(d) in JPH else '','G' if d in G else '','LF' if d in lastFri else '',round(r5(d),2),round(r1(d),2),round(ma(d,20),2),round(ma(d,50),2))
def job3(a):
    n,ds,q,tz,seed=a; off=np.arange(-1440,8640,15); V=px(UJ,ds,tz,off).astype(np.float32); q=np.random.default_rng(seed).permutation(q) if seed else q
    return n,tz,seed,len(q),[(h,fm(int(off[i])),fm(int(off[j]))) for h,i,j in best(V,q,600,2.0)]
y=A[(A.strategy=='A3')&A.pips.notna()]; q=y.pips.values; a4=A[(A.strategy=='A4')&A.pips.notna()&(A.date<=L_)]
if __name__=='__main__':
    print('A4',[(S_(d),round(p,1)) for d,p in zip(a4.date,a4.pips)])
    J=[(n,ds,q,tz,s) for n,ds in(('from Fri',list(y.date)),('from 5x day',[nxt(d)-dt.timedelta(4) for d in y.date])) for tz in('JST','NY') for s in(0,1,2,3)]
    with Pool(4) as P:
        for r in P.imap(job3,J): print(*r[:4],r[4] if r[2]==0 else r[4][0][0])
