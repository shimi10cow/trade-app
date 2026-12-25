"""12/25 bug check: the chart draws lines straight in BAR INDEX (weekends squeezed out); our code valued lines in calendar time.
Recompute line breaks in bar index and compare."""
exec(open('tlu.py').read().split("R=[]")[0])
def mk(tf):
    J=BAR[tf][0]; O=J-BAR[tf][5]
    def ix(t):
        k=O.searchsorted(t,'right')-1
        if k<0: return (t-O[0])/BAR[tf][5]
        if k>=len(O)-1: return k+(t-O[k])/BAR[tf][5]
        return k+min(1.0,(t-O[k])/max(1,O[k+1]-O[k]))
    return ix
IX={tf:mk(tf) for tf in BAR}
def brk2(tf,t1,p1,t2,p2,v,frm=None,bi=True):
    J,h,l,c,A,L=BAR[tf]; ix=IX[tf]; i=J.searchsorted((frm or t2)+L)
    a1,a2=(ix(t1),ix(t2)) if bi else (t1,t2)
    for k in range(i,min(len(J),i+800)):
        tt=ix(J[k]-L) if bi else J[k]-L
        if v*(c[k]-(p1+(p2-p1)*(tt-a1)/(a2-a1)))<0: return int(J[k])
    return None
if __name__=='__main__' or True:
    import collections
    d=collections.Counter()
    for tf in ('H4','H1'):
        for r in PT[tf]:
            if not any(a<=r[4]<=b for _,a,b in WIN): continue
            b0=r[7]; b1=brk2(tf,r[2],r[3],r[4],r[5],r[6])
            d[(tf,'n')]+=1
            if b0!=b1:
                d[(tf,'割れ時刻が変わる')]+=1
                if b0 and b1 and b1-b0>1440: d[(tf,'1日以上遅くなる')]+=1
    print(d)
# how much: compare r[7] semantics — r[7] may be stored differently; check our own calendar recompute vs bar index
d=collections.Counter()
for tf in ('H4','H1'):
    for r in PT[tf]:
        if not any(a<=r[4]<=b for _,a,b in WIN): continue
        b0=brk2(tf,r[2],r[3],r[4],r[5],r[6],bi=False); b1=brk2(tf,r[2],r[3],r[4],r[5],r[6]); d[(tf,'n')]+=1
        if r[7]==b0: d[(tf,'保存の割れ=カレンダー計算')]+=1
        if b0!=b1: d[(tf,'変わる')]+=1
        if b0 and b1 and b1-b0>=1440: d[(tf,'1日以上遅く')]+=1
        if b0 and not b1: d[(tf,'割れなくなる')]+=1
print(d)
