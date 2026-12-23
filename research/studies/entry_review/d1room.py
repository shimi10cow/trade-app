"""'D1 still has room' (12/23 user): D1 Dow in the view direction, a consolidation (H4/D1 range or triangle with several highs and lows,
little net move) broken, and the move since then is still early (wave 1-3: at most 1 completed D1 pullback)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/neckwait.py').read().split("def fortdist")[0])
P1=DW['D1']['piv']
BIG=3.0
def big(v,tb,t):
    """the breakout started a real wave: price went BIG*ATR(D1) beyond the breakout close (by time t)"""
    k=DJ.searchsorted(tb,'right')-1; i=DJ.searchsorted(t,'right')
    ext=(Dh[k:i].max() if v>0 else Dl[k:i].min()); return v*(ext-Dc[k])>=BIG*AD[k]
def base_break(v,t,back=250):
    """latest consolidation broken in direction v: D1 window of 15/25/40 bars, width <= 6 ATR(D1), >=2 D1 highs and lows inside,
    and a D1 close beyond it; or the same on H4 (60/120 bars, width <= 4 ATR(D1), H4 pivots)"""
    i=DJ.searchsorted(t,'right')-1; best=None
    for L in (15,25,40):
        for k in range(i,max(L,i-back),-1):
            hi,lo=Dh[k-L:k].max(),Dl[k-L:k].min()
            if (hi-lo)>6*AD[k] or not((Dc[k]>hi) if v>0 else (Dc[k]<lo)): continue
            piv=[r for r in P1 if DJ[k-L]<=r[2]<DJ[k]]
            if sum(r[1]==1 for r in piv)>=2 and sum(r[1]==-1 for r in piv)>=2 and big(v,DJ[k],t): best=max(best or 0,DJ[k]); break
    j=HJ.searchsorted(t,'right')-1; P4=DW['H4']['piv']
    for L in (60,120):
        for k in range(j,max(L,j-back*6),-1):
            hi,lo=Hh[k-L:k].max(),Hl[k-L:k].min(); ad=AD[DJ.searchsorted(HJ[k])-1]
            if (hi-lo)>4*ad or not((Hc[k]>hi) if v>0 else (Hc[k]<lo)): continue
            piv=[r for r in P4 if HJ[k-L]<=r[2]<HJ[k]]
            if sum(r[1]==1 for r in piv)>=3 and sum(r[1]==-1 for r in piv)>=3 and big(v,HJ[k],t): best=max(best or 0,HJ[k]); break
    return best
def room(v,t):
    if st('D1',t)[1]!=v: return '日足が逆'
    tb=base_break(v,t)
    if tb is None: return '基盤なし'
    k=DJ.searchsorted(tb,'right')-1
    pb=[r for r in P1[:PK['D1'].searchsorted(t,'right')] if r[1]==-v and r[2]>tb]
    i=DJ.searchsorted(t,'right'); mv=v*((Dh[k:i].max() if v>0 else Dl[k:i].min())-Dc[k])/AD[k]
    return f"基盤ブレイク {f(tb)[:8]}、その後の日足の押し {len(pb)} 回、ブレイクから最大 {mv:.0f} 日足ATR"
X['t']=[int(pd.Timestamp('20'+w).value//60_000_000_000) for w in X.when]; X['v']=X['目線'].map({'買':1,'売':-1})
X['日足の余地']=[room(v,t) for t,v in zip(X.t,X.v)]
X['初めの方']=X['日足の余地'].str.contains('押し [01] 回')
print(X[['when','目線','その後2日','日足の余地','初めの方']].to_string(index=False))
print(pd.crosstab(X['初めの方'],X['その後2日']))

X=X.drop_duplicates(subset=['その後2日'],keep='first') if False else X
keep=[]; last=None
for _,r in X.iterrows():
    if last is not None and r.v==last.v and r.t-last.t<3*1440 and r['その後2日']==last['その後2日']: continue
    keep.append(r); last=r
K=pd.DataFrame(keep)
L=[]
for _,r in K.iterrows():
    kind={'そのまま':'逆のネック抜け・目線そのまま','様子見':'逆のネック抜け・様子見','反対':'逆のネック抜け・反対'}[r['その後2日']]
    q=("H4 で目線と逆のダブル" + ("トップ" if r.v>0 else "ボトム") + "のネックを抜けた所。" +
       {"そのまま":"目線は変えていない。","様子見":"ここで様子見にした。","反対":"ここで反対の目線にした。"}[r['その後2日']] +
       " 自動の読み：" + r['日足の余地'] + "。日足の何波目か・基盤の場所は合ってる？ 目線を変えた／変えなかった決め手は？")
    L.append(dict(id=f"EURUSD-N{int(r.t)}",t=int(r.t),s=int(r.v),kind=kind,q=q,text=q,items=[[r['日足の余地'],True]]))
P=f'{SP}/review/data/check_EURUSD.json'; J=json.load(open(P)); J['look']=L; json.dump(J,open(P,'w'),ensure_ascii=False)
print(len(L),[x['kind'][-4:] for x in L])
