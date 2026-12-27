import json,datetime,pandas as pd,numpy as np
SP='/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad'
U=pd.DataFrame(json.load(open(f'{SP}/long20/env2_U2018.json'))); F5=pd.DataFrame(json.load(open(f'{SP}/long20/f5_2018.json')))
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if not o.get('del') and o['type'] in('pb','ps') and 25246080<=o['t1']<25442280]
TFM={'M15':15,'H1':60,'H4':240}
def mark_t(te): return min(O,key=lambda o:abs(o['t1']+TFM.get(o.get('tf') or 'H1',60)-te))['t1']
hr=lambda t:f"{(t//60)%24}時"
def items(r):
    return [[f"H4 の段階：H4 の始まりから H1 で更新 {int(r['drops'])} 回" if r['drops']==r['drops'] else 'H4 の段階：H4 が逆向き',True],
            [f"H4 の戻りまで {r['d']:.1f}ATR",True],[f"日足の効率 {r['d1er']:.2f}（0.2 未満はレンジ気味）",True],[f"時間 {hr(int(r['t']))}（日本時間）",True]]
L=[]
def add(kind,r,q,t=None):
    t=int(t if t is not None else r['t']); L.append(dict(id=f'EURUSD-Q{t}',t=t,s=int(r['s']),kind=kind,q=q,text=q,items=items(r)))
M=U[U.grp=='▲▼']; C=U[U.grp=='候補']
for _,r in M.iterrows():
    if r.r3==1: add('伸びた ▲▼',r,f"大きく伸びた ▲▼（10 日で最大 +{r.mfe:.1f}R）。入った時、チャートの何が良かった？（効いた線・形・勢い・伸びる余地など）",mark_t(r.t))
for _,r in M.iterrows():
    if r.r3==0: add('伸びなかった ▲▼',r,f"伸びなかった ▲▼（最大 +{r.mfe:.1f}R で戻された）。今見て、伸びた ▲▼ と何が違った？",mark_t(r.t))
for _,r in C.iterrows():
    if r.r3==1: add('▲▼ なし・伸びた',r,f"▲▼ はないが伸びた所（最大 +{r.mfe:.1f}R）。その時入れた？ 入れないなら何が足りなかった？")
lost=C[C.r3==0]
for w in ('18-01-27','18-03-29','18-04-18','18-05-09'):
    X=lost[lost.when.str.startswith(w)]
    if len(X): add('▲▼ なし・伸びず',X.iloc[0],"▲▼ がなく、伸びなかった所。入らない理由は？（伸びた所との違い）")
W=F5[(F5.wide.fillna('').str.contains('H4|H1'))&(F5.t<25442280)]
for _,r in W.iterrows():
    r=r.copy(); r['d1er']=np.nan if 'd1er' not in r else r['d1er']
    add('広い線まで戻った',r,"H4・H1 の急な線が割れた後の、広い線まで戻ってきた所（自動ではここで入ると、どの期間でもはっきり悪い）。入らない理由として合ってる？ 何を見て避ける？")
for x in L:
    if x['items'][2][0].startswith('日足の効率 nan'): x['items'].pop(2)
L.sort(key=lambda x:x['t'])
P=f'{SP}/review/data/check_EURUSD.json'; J=json.load(open(P)); J['look']=L; json.dump(J,open(P,'w'),ensure_ascii=False)
from collections import Counter; print(len(L),Counter(x['kind'] for x in L))
