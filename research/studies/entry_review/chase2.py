"""13-4 again, at M15 level. Wave start W = the extreme since the latest top of the last 10 days (buy: lowest low since the highest high, confirmed or not).
 初動: the pullback's M15 extreme x is W itself (within 0.3 ATR4) -> the ideal entry is the FIRST M15 trigger after W; delay = entry - ideal.
 追撃: price had already moved >= 1 ATR4 away from W before this pullback -> a separate entry type (continuation)."""
import sys,collections; sys.argv=['x','rm','1.0']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0])
def wave(v,t0,te):
    j0,j1=MJ.searchsorted(t0-10*1440),MJ.searchsorted(t0,'right'); hs=(Mh if v>0 else Ml)[j0:j1]      # the latest top (incl. not yet confirmed) in the last 10 days
    ts=int(MJ[j0+int(np.argmax(hs) if v>0 else np.argmin(hs))])
    i0,i1=MJ.searchsorted(ts),MJ.searchsorted(te,'right'); seg=(Ml if v>0 else Mh)[i0:i1]
    k=int(np.argmin(seg) if v>0 else np.argmax(seg)); return int(MJ[i0+k]),seg[k]
def classify(v,t0,te,tent,a4):
    tw,W=wave(v,t0,te)
    i0,i1=MJ.searchsorted(t0-4*60),MJ.searchsorted(te,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
    if v*(x-W)>=1.0*a4: kind='追撃'
    elif v*(x-W)<=0.3*a4: kind='初動'
    else: kind='間'
    r=trig(v,tw,tw+2*1440,W,a4); ideal=r[0] if r and r[1]!='失敗' else None
    j0=MJ.searchsorted(ideal,'right')-1 if ideal else None; j1=MJ.searchsorted(tent,'right')-1
    late=(tent-ideal)/60 if ideal else np.nan; lp=v*(Mc[j1]-Mc[j0])/a4 if ideal else np.nan
    return kind,late,lp
E=[]; USED.clear()
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
C=[]
for e in ent:
    took=[o for o in M if (1 if o['type']=='pb' else -1)==e['v'] and e['t0']-4*60<=o['t1']<=e['te']+8*60]
    k,l,p=classify(e['v'],e['t0'],e['te'],e['te'],e['a4']); C.append(dict(種類=k,遅れ時間=l,遅れATR4=p,取った=bool(took)))
C=pd.DataFrame(C); yrs=sum((b-a)/525600 for _,a,b in WIN)
print('候補（あなたの目線）',len(C),'→ 種類ごと（年あたり・取った）'); print(C.groupby('種類').取った.agg(['count','sum']).assign(年=lambda d:(d['count']/yrs).round()).T.to_string())
# the user's own marks, same classification (pullback = the 8h before the mark)
R=[]
for o in M:
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    k,l,p=classify(v,t-8*60,t,t,a4); R.append(dict(種類=k,遅れ時間=l,遅れATR4=p,why=o.get('why')))
R=pd.DataFrame(R)
print('\nあなたの印 60 の種類:',R.種類.value_counts().to_dict())
for nm,X in (('あなたの印',R),('候補・取った',C[C.取った]),('候補・取らなかった',C[~C.取った])):
    for k in ('初動','間'):
        Y=X[X.種類==k]
        if len(Y): print(f"{nm} {k}: {len(Y)} 個、理想（底の後の最初のきっかけ）からの遅れ 中央値 {Y.遅れ時間.median():.1f} 時間・{Y.遅れATR4.median():+.2f} ATR4、"
                          f"2 時間以上遅れ {int((Y.遅れ時間>=2).sum())}")
print()
for o in sorted(M,key=lambda o:o['t1']):
    v=1 if o['type']=='pb' else -1; t=o['t1']; a4=A4[HJ.searchsorted(t,'right')-1]
    tw,W=wave(v,t-8*60,t); i0,i1=MJ.searchsorted(t-8*60),MJ.searchsorted(t,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
    if v*(x-W)>=1.0*a4: print(' 追撃',f(t),'買' if v>0 else '売','波の始まり',f(tw),f'押しの極値は波の始まりから {v*(x-W)/a4:.1f} ATR4',o.get('why'))
