import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/y2010.py').read().split("g=lambda t:")[0])
H4=F['H4']; CT4={s:np.array(H4.J.values[ctl(H4,s,40)])+240 for s in (1,-1)}
R=pd.read_json(f'{SP}/long20/area2010.json')
def h4ct(s,t,days):    # the H4 counter line (rising line for a sell) broke toward s within `days`, i.e. the H4 correction is over
    return bool(((CT4[s]>t-days*1440)&(CT4[s]<=t)).any())
def sm(D): return f"{len(D):3} 回 2R {D.r2.mean()*100:3.0f}% 3R {D.r3.mean()*100:3.0f}% 中央 {D.mfe.median():.1f}R"
for days in (2,4,7):
    R['h4ct']=[h4ct(s,t,days) for s,t in zip(R.s,R.t)]
    print(f'H4 の逆向きの線（売りなら上昇の線）を {days} 日以内に割った：',' / '.join(f"{g} {int(R.h4ct[R.grp==g].sum())}/{int((R.grp==g).sum())}" for g in ('▲▼','OK','遅い','その他の入らない','候補')))
    C=R[R.grp=='候補']; print('   候補 割った',sm(C[C.h4ct]),'| 割ってない',sm(C[~C.h4ct]))
