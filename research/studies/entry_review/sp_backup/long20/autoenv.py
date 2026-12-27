"""Higher-timeframe environment for the auto-view candidates: D1 / weekly wave structure, trend vs range."""
import sys,json,numpy as np,pandas as pd
src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/autoyear.py').read().split("rows=[]")[0]
exec(src)
Y=sys.argv[4]; C=json.load(open(f'{SP}/long20/auto_{Y}.json'))
# weekly bars from the full history (Monday-based weeks)
W=m.resample('W-SUN').agg(agg).dropna().copy(); W['J']=server_to_jst_min(pd.DatetimeIndex(W.index-pd.Timedelta(days=6))); W=W.reset_index(drop=True)
def wpivots(k=2):
    hi,lo=W.h.values,W.l.values; out=[]
    for i in range(k,len(W)-k):
        if hi[i]>=hi[i-k:i+k+1].max(): out.append((i,1,hi[i]))
        if lo[i]<=lo[i-k:i+k+1].min(): out.append((i,-1,lo[i]))
    return out
WP=wpivots(); WJ=W.J.values
def structure(piv):
    """piv: list of (kind,price) in time order. up = last two highs rising and last two lows rising; down = both falling; else range"""
    H=[p for k,p in piv if k==1][-2:]; L=[p for k,p in piv if k==-1][-2:]
    if len(H)<2 or len(L)<2: return 'わからない'
    if H[1]>H[0] and L[1]>L[0]: return '上昇'
    if H[1]<H[0] and L[1]<L[0]: return '下降'
    return 'レンジ'
def er(c): return abs(c[-1]-c[0])/np.abs(np.diff(c)).sum() if len(c)>2 and np.abs(np.diff(c)).sum()>0 else np.nan
D=F['D1']
def env(s,t):
    i=D.J.searchsorted(t,'right')-1; c=D.c.values
    dp=[(r[1],r[3]) for r in known(DW['D1']['piv'],t)]
    d1s=structure(dp[-6:]); d1er=er(c[max(0,i-40):i+1])
    hh=D.h.values[max(0,i-60):i+1].max(); ll=D.l.values[max(0,i-60):i+1].min(); pos=(c[i]-ll)/(hh-ll) if hh>ll else np.nan
    a=D.atr.values[i]; width=(hh-ll)/a
    # D1 swings in the trade direction since the D1 trend started (D1 wave count)
    T,S=STc['D1']; k=T.searchsorted(t,'right')-1; d1w=np.nan
    if k>=0 and S[k]==s:
        while k>0 and S[k-1]==s: k-=1
        o=DW['D1']['st'][k][3]; d1w=sum(1 for r in known(DW['D1']['piv'],t) if r[2]>=o and r[1]==s)
    # weekly: pivots confirmed by t (2 weeks after the pivot week)
    wi=WJ.searchsorted(t,'right')-1
    wp=[(kk,p) for (ii,kk,p) in WP if ii+2<=wi-1]
    ws=structure(wp[-6:]); wer=er(W.c.values[max(0,wi-26):wi])
    al=lambda lab: (lab=='上昇' and s>0) or (lab=='下降' and s<0)
    return dict(d1s=d1s,d1_with=al(d1s),d1er=round(d1er,2),pos=round(pos if s>0 else 1-pos,2),width=round(width,1),d1w=d1w,ws=ws,w_with=al(ws),wer=round(wer,2))
rows=[dict(r,**env(r['s'],r['t'])) for r in C]
json.dump(rows,open(f'{SP}/long20/env_{Y}.json','w'),default=float,ensure_ascii=False); print(Y,len(rows))
