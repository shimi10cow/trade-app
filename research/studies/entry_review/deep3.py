"""Deep dive after the 12/23 flow feedback: (1) D1 wave count with a tolerant origin, (2) how big a 'clear' break is, (3) D1 range detector"""
import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/waitrule.py').read().split("# 1) at the user's")[0].replace("CL=float(sys.argv[1]) if len(sys.argv)>1 else 0.3; NB=int(sys.argv[2]) if len(sys.argv)>2 else 2","CL=0.6; NB=3"))
S1=DW['D1']['st']; PD=DW['D1']['piv']
def segs(minlen):
    """D1 trend segments; opposite segments shorter than minlen days are merged into the surrounding trend"""
    G=[]
    for k,r in enumerate(S1):
        if r[1] not in(1,-1): continue
        if G and G[-1][1]==r[1]: continue
        G.append([r[0],r[1]])
    out=[]
    for i,g in enumerate(G):
        nxt=G[i+1][0] if i+1<len(G) else 10**10
        if out and (nxt-g[0])<minlen*1440 and i+1<len(G) and G[i+1][1]==out[-1][1]: continue
        if out and out[-1][1]==g[1]: continue
        out.append(g)
    return out
def dwaves(t,v,minlen,thr):
    G=[g for g in segs(minlen) if g[0]<=t]
    G=[g for g in G if g[1]==v]
    if not G: return None
    tf=G[-1][0]; P=[r for r in PD[:PK['D1'].searchsorted(tf,'right')] if r[1]==-v]
    if not P: return None
    org=P[-1][2]; ext=P[-1][3]; d=v; n=1
    for r in PD[:PK['D1'].searchsorted(t,'right')]:
        if r[2]<=org: continue
        A=AD[DJ.searchsorted(r[2])-1]*thr
        if d*(r[3]-ext)>0: ext=r[3]
        elif d*(ext-r[3])>=A: n+=1; d=-d; ext=r[3]
    return n
U=[('03-09-29',1,'1'),('04-02-19',1,'5'),('10-03-04',-1,'3'),('10-04-16',-1,'4〜5'),('18-01-18',1,'3')]
import datetime
def tj(s): return int(datetime.datetime.strptime(s,'%y-%m-%d').replace(tzinfo=datetime.UTC).timestamp()//60)+12*60
print('(1) 日足の波：あなたの数え方との比較')
for ml in (0,10,20,30):
    for thr in (1.5,2.0,3.0):
        print(f'  短い逆転換を無視 {ml:>2} 日・波の大きさ {thr} 日足ATR :',' '.join(f"{u[0]}={dwaves(tj(u[0]),u[1],ml,thr)}(あなた{u[2]})" for u in U))
def origin(t,v,ml=10):
    G=[g for g in segs(ml) if g[0]<=t and g[1]==v]
    tf=G[-1][0]; P=[r for r in PD[:PK['D1'].searchsorted(tf,'right')] if r[1]==-v]; return P[-1][2]
def zz(t,v,org,k,fr):
    """zigzag on D1 highs/lows from org; a new wave when price retraces >= max(k ATR, fr * last wave)"""
    i0=DJ.searchsorted(org); i1=DJ.searchsorted(t,'right'); d=v; ext=(Dh if v>0 else Dl)[i0]; st=(Dl if v>0 else Dh)[i0]; n=1; legs=[]
    for i in range(i0+1,i1):
        hi,lo=Dh[i],Dl[i]
        if d>0:
            if hi>ext: ext=hi
            elif ext-lo>=max(k*AD[i],fr*abs(ext-st)): legs.append(ext-st); n+=1; d=-1; st=ext; ext=lo
        else:
            if lo<ext: ext=lo
            elif hi-ext>=max(k*AD[i],fr*abs(ext-st)): legs.append(st-ext); n+=1; d=1; st=ext; ext=hi
    return n
print('起点（日足ダウの転換前の極値、短い逆転換 10 日は無視）:',' '.join(f"{u[0]}→{f(origin(tj(u[0]),u[1]))[:8]}" for u in U))
for k in (1.0,2.0):
    for fr in (0.25,0.38,0.5):
        print(f'  ジグザグ {k}ATR か 前の波の {fr} 戻し:',' '.join(f"{u[0]}={zz(tj(u[0]),u[1],origin(tj(u[0]),u[1]),k,fr)}(あなた{u[2]})" for u in U))
print('\n(2) 明確な割れの量：目線中に H4 の押し安値（戻り高値）を終値で割った所')
R=[]
for name,a,b in WIN:
    seen=set()
    for i in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=HJ[i]; u=uview(t)
        if u not in(1,-1): continue
        P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==-u]
        if not P: continue
        r=P[-1]
        if r[0] in seen or u*(Hc[i]-r[3])>=0: continue
        seen.add(r[0]); a4=A4[i]
        n=0
        while i+n<len(Hc) and u*(Hc[i+n]-r[3])<0 and n<30: n+=1      # closes in a row beyond
        dep=max(-u*(Hc[i:i+min(n,6)]-r[3]))/a4                        # deepest close in the first 6 bars, ATR4
        body=abs(Hc[i]-Hc[i-1])/a4
        ch=any(e[1]!=u for e in EV if t-6*60<=e[0]<=t+2*1440)
        R.append(dict(when=f(t),目線=u,続いた本数=n,深さ=round(dep,2),最初の足の実体=round(body,2),変えた=ch))
X=pd.DataFrame(R); print(len(X),'回、うち 2 日以内に変えた',X.変えた.sum())
X['本数']=pd.cut(X.続いた本数,[0,1,3,6,12,99],labels=['1本','2-3本','4-6本','7-12本','13本〜'])
print(X.groupby('本数',observed=True).変えた.agg(['count','sum']).T.to_string())
X['深さ帯']=pd.cut(X.深さ,[-1,0.3,0.7,1.2,99],labels=['〜0.3','0.3-0.7','0.7-1.2','1.2〜'])
print(X.groupby('深さ帯',observed=True).変えた.agg(['count','sum']).T.to_string())
print(pd.crosstab([X.本数],[X.深さ帯],values=X.変えた,aggfunc=lambda s:f"{int(s.sum())}/{len(s)}").fillna('').to_string())
for w in ('03-09-29','10-02-27','10-05-28','18-01-18','18-03-19'):
    print('  コメントで「明確でない」:',X[X.when.str.startswith(w[:5])][['when','続いた本数','深さ','変えた']].to_string(index=False,header=False).replace('\n',' | '))
print('\n(3) 日足レンジの判定：高値・安値が同じエリアに何回できたか、高値（安値）更新が何日できていないか')
def rng(t,N=40):
    i=DJ.searchsorted(t,'right')-1; hi,lo=Dh[i-N+1:i+1].max(),Dl[i-N+1:i+1].min(); a=AD[i]
    P=[r for r in PD[:PK['D1'].searchsorted(t,'right')] if r[2]>=DJ[i-N+1]]
    nh=sum(r[1]==1 and hi-r[3]<=1.0*a for r in P); nl=sum(r[1]==-1 and r[3]-lo<=1.0*a for r in P)
    dh=i-(i-N+1+int(np.argmax(Dh[i-N+1:i+1]))); dl=i-(i-N+1+int(np.argmin(Dl[i-N+1:i+1])))
    return nh,nl,min(dh,dl),max(dh,dl),round((hi-lo)/a,1)
for name,a,b in WIN:
    print(' ',name)
    for t in range(a,b,14*1440):
        nh,nl,d1,d2,w=rng(t)
        lab='レンジ' if (nh>=2 and nl>=2) or d2>=15 and d1>=15 else 'トレンド'
        print(f"    {f(t)[:8]} 天井付近の高値{nh} 底付近の安値{nl} 更新なし {d1}/{d2}日 幅{w}ATR → {lab}")
