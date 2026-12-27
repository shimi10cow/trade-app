import os,json
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1',RUNMAX='3.5',IMPX='3')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
import datetime,collections
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
K=json.load(open('view_h4.json'))
print('良い所で h4 目線が出せなかったもの')
for x in L:
    if x['label']!=1: continue
    if any(e['v']==x['v'] and abs(e['te']-x['te'])<=240 for e in K): continue
    t0=int(x['id'].split('Q')[1].split('e')[0]); D=DW['D1']['st']; kd=SK['D1'].searchsorted(t0,'right')-1
    k=T4.searchsorted(t0,'right')-1
    # when did H4 turn to v after t0?
    nxt=[s for s in S4[k+1:] if s[1]==x['v']]; 
    print(' ',f(x['te']),'買' if x['v']>0 else '売','H4ダウ',h4tr(t0),'日足',D[kd][1],'| H4 が同じ向きになるのは', f(nxt[0][0]) if nxt else '-', ' H4 が逆になってから', round((t0-S4[k][0])/1440,1),'日')
c=collections.Counter()
for e in K:
    u=uview(e['t0']); c['あなたの目線と同じ' if u==e['v'] else ('あなたは様子見' if u==0 else ('逆' if u==-e['v'] else '目線なし'))]+=1
print('h4 目線の候補',len(K),dict(c))
