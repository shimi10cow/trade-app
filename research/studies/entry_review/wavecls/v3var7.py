"""1/2 V3：線に触れた下落を、何時間で 2 ATR4 以上下げたら急落と見るか（4・6・8・12・24 本、直前の H1 の山から何本以内）を答えと比べる。残す条件は 7 回目と同じ。"""
import json,pickle,runpy,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3h.pkl','rb'))
A={}
for f in ['db/v12345_ans2_20270102.json','db/v3rd_ans_20270102.json','db/v3_4_ans_20270102.json','db/v3_5_ans_20270102.json','db/v3_6_ans_20270102.json']: A.update(json.load(open(f)))
X=[]; seen=set()
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102_before_v3_4.json','results/sel_dm_20270102_before_v3_5.json','results/sel_dm_20270102_before_v3_6.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3' or (s,k) in seen: continue
      seen.add((s,k)); te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      nt=A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}",{}).get('note','')
      if not nt or '迷う' in nt: continue
      if '消したい' in nt or 'エンリーしたくない' in nt: ans='切る'
      elif '残す' in nt or 'OK' in nt or 'Ok' in nt or '切らない' in nt or 'ありから' in nt or 'いいか' in nt: ans='残す'
      else: continue
      X.append((ans,O.get((s,te,v)),s+' '+str(ts(e['t0']))[:10]))
def rule(o,w,mx=None):
    if not o: return '残す'
    if w=='leg':
        if not (o['LEG'][0]>=2 and o['LEG'][1]<=mx): return '残す'
    elif o['DW'][w]<2: return '残す'
    return '切る' if o['cut'] else '残す'
R=[]
for w in (4,6,8,12,24): R.append((w,None))
for mx in (6,8,12,16,24): R.append(('leg',mx))
for w,mx in R:
    r=[(a,rule(o,w,mx)) for a,o,_ in X]
    print(f"{('直前の H1 の山から ' + str(mx) + ' 本以内') if w=='leg' else (str(w) + ' 本')}：合う {sum(a==b for a,b in r)}/{len(r)}、消したい {sum(a==b=='切る' for a,b in r)}/{sum(a=='切る' for a,b in r)}、残す {sum(a==b=='残す' for a,b in r)}/{sum(a=='残す' for a,b in r)}")
