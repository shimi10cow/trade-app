"""Deep pullback: since the current leg's extreme (H1-level), how far has price pulled back (ATR4) and what share of the leg."""
import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/area2010.py').read().split("rows=[]\nfor i,dd")[0])
H1=F['H1']
def deep(s,t):
    """leg = from the last H4 return level (or view origin) to the extreme; pullback = the furthest counter move since that extreme"""
    tv=vstart(t)
    if tv is None: return dict(pb=np.nan,retr=np.nan,pbh=np.nan)
    P=known(PV4,t); pb=[r for r in P if r[1]==-s and r[2]>=tv]
    i0=H1.J.searchsorted(pb[-1][2] if pb else tv); i1=H1.J.searchsorted(t,'right')
    hi=H1.h.values[i0:i1]; lo=H1.l.values[i0:i1]
    if len(hi)<2: return dict(pb=np.nan,retr=np.nan,pbh=np.nan)
    if s<0: k=lo.argmin(); ex=lo[k]; start=hi[:k+1].max(); back=hi[k:].max()
    else:   k=hi.argmax(); ex=hi[k]; start=lo[:k+1].min(); back=lo[k:].min()
    a=atr4(t); leg=abs(ex-start); dep=abs(back-ex)
    return dict(pb=round(dep/a,2),retr=round(dep/leg,2) if leg>0 else np.nan,pbh=round((t-H1.J.values[i0+k])/60,0))
R=pd.read_json(f'{SP}/long20/area2010.json')
D=pd.DataFrame([deep(s,t) for s,t in zip(R.s,R.t)]); R=pd.concat([R,D],axis=1)
tfm={g(o['t1']):o.get('tf') for o in O if o['type'] in('pb','ps')}
R['tf']=[tfm.get(w) if g_=='▲▼' else 'M15' for w,g_ in zip(R.when,R.grp)]
print('グループごとの押しの深さ（中央）')
for k in ('▲▼','OK','遅い','その他の入らない','候補'):
    X=R[R.grp==k]; print(f'  {k:8} 押し {X.pb.median():.2f}ATR4  レッグに対して {X.retr.median()*100:.0f}%  伸び切りから {X.pbh.median():.0f} 時間  損切り幅 {X.R_atr.median():.2f}')
print('  ▲▼ を置いた足ごとの損切り幅：',R[R.grp=='▲▼'].groupby('tf').R_atr.median().round(2).to_dict())
def sm(X): return f"{len(X):3} 回 2R {X.r2.mean()*100:3.0f}% 3R {X.r3.mean()*100:3.0f}% 中央 {X.mfe.median():.1f}R"
C=R[R.grp=='候補']
print('\n候補：押しの深さで分ける')
for lo,hi in ((0,0.8),(0.8,1.5),(1.5,99)): print(f'  押し {lo}〜{hi}ATR4:',sm(C[(C.pb>=lo)&(C.pb<hi)]))
for lo,hi in ((0,0.3),(0.3,0.5),(0.5,9)): print(f'  戻し率 {lo*100:.0f}〜{hi*100:.0f}%:',sm(C[(C.retr>=lo)&(C.retr<hi)]))
print('\nラベルの通り方と候補（深い押しのルール案）')
L=R[R.grp!='候補']
for n,f in (('押し 0.8ATR4 以上',lambda r: r.pb>=0.8),('押し 1.0ATR4 以上',lambda r: r.pb>=1.0),('戻し率 30% 以上',lambda r: r.retr>=0.3),
            ('押し 0.8 以上 かつ 進んでいない（更新 10 回未満）',lambda r: r.pb>=0.8 and not(r.drops>=10)),
            ('押し 0.8 以上、進んだら（10 回以上）押し 1.5 以上',lambda r: r.pb>=(1.5 if r.drops>=10 else 0.8))):
    m=C.apply(f,axis=1); ml=L.apply(f,axis=1)
    print(f'  {n}: 候補 通る',sm(C[m]),'| 落ちる',sm(C[~m]))
    print('      ラベル 通る '+' / '.join(f"{k} {int(ml[L.grp==k].sum())}/{int((L.grp==k).sum())}" for k in ('▲▼','OK','遅い','その他の入らない')))
R.to_json(f'{SP}/long20/deep2010.json',orient='records',force_ascii=False)
