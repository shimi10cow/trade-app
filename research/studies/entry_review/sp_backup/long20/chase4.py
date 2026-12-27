"""12/24 user definition: an entry belongs to the M15 trend (turned by an M15 Dow turn or TL break) it is in. Inside the same M15 trend = the same entry
(delay = entry - start of that M15 trend). After the M15 trend has been corrected and turned again = a separate (continuation) entry.
n = how many M15 trends in the view direction have started since the wave start W (the pullback extreme)."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase2.py').read().split("E=[]; USED.clear()")[0])
SEG=[(int(r[0]),r[1]) for k,r in enumerate(SM) if r[1] in(1,-1) and (k==0 or SM[k-1][1]!=r[1])]
ST=np.array([s[0] for s in SEG])
def m15pos(v,t,tw):
    k=ST.searchsorted(t,'right')-1
    if k<0 or SEG[k][1]!=v: return None,None
    ts=SEG[k][0]; n=sum(1 for s in SEG if s[1]==v and tw<=s[0]<=ts)
    return max(n,1),ts
def info(v,t,t0,a4):
    tw,W=wave(v,t0,t); n,ts=m15pos(v,t,tw)
    if n is None: return dict(n='M15 が逆',遅れ=np.nan,遅れATR4=np.nan)
    j0,j1=MJ.searchsorted(ts,'right')-1,MJ.searchsorted(t,'right')-1
    return dict(n=('同じ M15 トレンド（1 本目）' if n==1 else f'{min(n,4)}{"+" if n>=4 else ""} 本目（別エントリー）'),遅れ=(t-ts)/60,遅れATR4=v*(Mc[j1]-Mc[j0])/a4)
R=[]
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    R.append(dict(info(v,t,t-8*60,a4),誰='あなたの印'))
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
for e in E:
    if e['trig'] in('失敗','時間切れ'): continue
    took=any((1 if o['type']=='pb' else -1)==e['v'] and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
    R.append(dict(info(e['v'],e['te'],e['t0'],e['a4']),誰='候補・取った' if took else '候補・取らなかった'))
X=pd.DataFrame(R)
print(pd.crosstab(X.n,X.誰).to_string()); print()
print(X[X.n!='M15 が逆'].groupby(['誰','n']).agg(数=('遅れ','size'),遅れ時間=('遅れ','median'),遅れATR4=('遅れATR4','median')).round(2).to_string())
print('\nあなたの印（1 本目）の遅れ：',np.round(np.sort(X[(X.誰=='あなたの印')&(X.n.str.startswith('同じ'))].遅れ.values),1).tolist())
