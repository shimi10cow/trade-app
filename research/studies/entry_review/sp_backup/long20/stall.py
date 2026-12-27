"""失速 detector (no time limit): in a view v, an H4 correction after the trend high H (lower highs), price closes beyond the correction's
last lower high LH (breakout), then BEFORE any high beyond H it closes back beyond the breakout level (A) or beyond the low made after the breakout / the correction low (B)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
def run(v,a,b,mode):
    hi,lo=(Hh,Hl) if v>0 else (-Hl,-Hh); c=Hc*v
    ev=[]; i=HJ.searchsorted(a); i1=HJ.searchsorted(b)
    while i<i1:
        t=HJ[i]; P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-40*1440]
        hs=[(r[2],r[3]*v) for r in P if r[1]==v]; ls=[(r[2],r[3]*v) for r in P if r[1]==-v]
        if len(hs)<2: i+=1; continue
        # trend high H = highest pivot high in the window; LH = last pivot high after it (lower)
        k=max(range(len(hs)),key=lambda q:hs[q][1]); H=hs[k]; after=[h for h in hs[k+1:] if h[1]<H[1]]
        if not after or c[i]<=after[-1][1] or c[i-1]>after[-1][1]: i+=1; continue
        LH=after[-1]; tb=i; cl=min([l[1] for l in ls if l[0]>H[0]],default=None)
        # after breakout: wait for new high beyond H (success) or stall
        j=i+1; low_after=None; res=None
        while j<len(Hc) and j<i+120:
            if hi[j]>H[1]: res=('伸びた',j); break
            if mode=='A' and c[j]<LH[1] and c[j-1]<LH[1]: res=('失速',j); break
            if mode=='B':
                ref=[l[1] for l in ls if l[0]>H[0]]
                Pj=[r for r in P4[:PK['H4'].searchsorted(HJ[j],'right')] if r[1]==-v and r[2]>HJ[tb]]
                lv=(Pj[-1][3]*v if Pj else cl)
                if lv is not None and c[j]<lv: res=('失速',j); break
            j+=1
        if res and all(e[1]!=int(HJ[res[1]]) for e in ev): ev.append((int(HJ[tb]),int(HJ[res[1]]),res[0],v))
        i+=1
    return ev
STALL=['03-10-27','10-04-16','18-04-04','04-02-19']
for mode in ('A','B'):
    E=[]
    for name,a,b in WIN:
        for v in (1,-1): E+=run(v,a,b,mode)
    E=[e for e in E if e[2]=='失速' and uview(e[1]-1)==e[3]]
    ch=[any(x[1]!=e[3] for x in EV if e[1]-12*60<=x[0]<=e[1]+2*1440) for e in E]
    hit=[w for w in STALL if any(f(e[1]).startswith(w[:5]) and abs(e[1]-[x[0] for x in EV if f(x[0]).startswith(w)][0])<=2*1440 for e in E)]
    print(f"{mode}: 目線中の失速 {len(E)} 回、あなたも 2 日以内に変えた {sum(ch)}、コメントで失速と言った 4 か所のうち拾えた {hit}")
    for e,c_ in zip(E,ch): print('   ',f(e[0]),'抜けた →',f(e[1]),'失速','目線','買' if e[3]>0 else '売','変えた' if c_ else '')
