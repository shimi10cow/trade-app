"""User trend lines vs auto propulsion lines (H4/H1): is the user's line among the auto lines, and how many other auto lines live and break meanwhile."""
import json,numpy as np,pandas as pd
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
exec(open(f'{SP}/long20/envtype.py').read().split("TFM={")[0])
PT=json.load(open(f'{SP}/review/data/ptl_EURUSD.json'))
U=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type']=='t' and not o.get('del') and o.get('tf') in('H4','H1')]
val=lambda r,t:r[3]+(r[5]-r[3])/(r[4]-r[2])*(t-r[2])
rows=[]
for u in U:
    tf=u['tf']; t1,t2=sorted([u['t1'],u['t2']]); p1,p2=(u['p1'],u['p2']) if u['t1']<=u['t2'] else (u['p2'],u['p1'])
    a=a4(t2); tol=(0.3 if tf=='H4' else 0.2)*a; side=1 if p2>p1 else -1
    end=u.get('rend') or t2
    best=None
    for r in PT[tf]:
        if r[6]!=side or r[2]>t2 or (r[7] and r[7]<t1): continue
        if abs(val(r,t1)-p1)<=tol and abs(val(r,t2)-p2)<=tol: best=r; break
    # other auto lines of the same side that broke between the user's 2nd point and the user's end
    others=[r for r in PT[tf] if r[6]==side and r[7] and t2<r[7]<=end and r is not best]
    rows.append(dict(tf=tf,side=side,match=best is not None,span=(t2-t1)/1440,user_days=(end-t2)/1440,
                     auto_break_after=((best[7]-t2)/1440 if best and best[7] else np.nan),other_breaks=len(others)))
X=pd.DataFrame(rows)
for tf,g in X.groupby('tf'):
    m=g[g.match]
    print(f"{tf}: あなたの線 {len(g)} 本、自動の推進TL と同じ線がある {len(m)} 本（{len(m)/len(g)*100:.0f}%）")
    print(f"   あなたの線が終わるまで 中央 {g.user_days.median():.1f} 日 ／ その間に、同じ向きの別の自動の線が割れた回数 中央 {g.other_breaks.median():.0f} 回（平均 {g.other_breaks.mean():.1f}）")
    if len(m): print(f"   同じ線だった時、自動の線が割れたのは 2点目から 中央 {m.auto_break_after.median():.1f} 日後（あなたの線の終わり 中央 {m.user_days.median():.1f} 日）")
