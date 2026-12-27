"""追撃 entries: a proper H1 correction inside the wave (user marks) vs a small M15 pause (too late). Retracement of the move, duration, H1 Dow."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/chase2.py').read().split("E=[]; USED.clear()")[0])
SH=DW['H1']['st']
def h1against(v,t0,te):
    k0,k1=SK['H1'].searchsorted(t0-12*60),SK['H1'].searchsorted(te,'right'); return any(SH[k][1]==-v for k in range(max(0,k0-1),k1))
def feat(v,t0,te,a4):
    tw,W=wave(v,t0,te); iw=MJ.searchsorted(tw); i1=MJ.searchsorted(te,'right')
    seg_top=(Mh if v>0 else Ml)
    # the extreme of the move before the pullback: max high between W and the pullback low
    i0=MJ.searchsorted(t0-8*60); ix=i0+int(np.argmin(Ml[i0:i1]) if v>0 else np.argmax(Mh[i0:i1])); x=(Ml if v>0 else Mh)[ix]
    if ix<=iw: return None
    pk=iw+int(np.argmax(Mh[iw:ix+1]) if v>0 else np.argmin(Ml[iw:ix+1])); P=seg_top[pk]
    mv=v*(P-W); rt=v*(P-x)/mv if mv>0 else np.nan
    dur=(MJ[ix]-MJ[pk])/60
    return dict(戻し率=rt,押しの時間=dur,押しの幅=v*(P-x)/a4,H1逆=h1against(v,MJ[pk],MJ[ix]))
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
R=[]
for e in E:
    if e['trig'] in('失敗','時間切れ'): continue
    k,_,_=classify(e['v'],e['t0'],e['te'],e['te'],e['a4'])
    if k!='追撃': continue
    took=any((1 if o['type']=='pb' else -1)==e['v'] and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
    if took: continue
    F=feat(e['v'],e['t0'],e['te'],e['a4'])
    if F: R.append(dict(F,誰='候補・取らなかった'))
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    if classify(v,t-8*60,t,t,a4)[0]!='追撃': continue
    F=feat(v,t-8*60,t,a4)
    if F: R.append(dict(F,誰='あなたの印'))
X=pd.DataFrame(R)
print(X.groupby('誰').agg(数=('戻し率','size'),戻し率=('戻し率','median'),押しの時間=('押しの時間','median'),押しの幅=('押しの幅','median'),H1逆=('H1逆','mean')).round(2).to_string())
for c,b in (('戻し率',[0,0.2,0.38,0.5,0.62,9]),('押しの時間',[0,4,8,16,99]),('押しの幅',[0,0.5,1,1.5,9])):
    print(pd.crosstab(pd.cut(X[c],b),X.誰).T.to_string()); print()
