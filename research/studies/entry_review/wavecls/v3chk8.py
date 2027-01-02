"""1/2 V3 7 回目の決め方を、今までの V3 の答え全部（2〜6 回目）と比べる。"""
import json,pickle,runpy,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3i.pkl','rb'))
A={}
for f in ['db/v12345_ans2_20270102.json','db/v3rd_ans_20270102.json','db/v3_4_ans_20270102.json','db/v3_5_ans_20270102.json','db/v3_6_ans_20270102.json']: A.update(json.load(open(f)))
ok=ng=0; seen=set(); cc={'消':[0,0],'残':[0,0]}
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
      o=O.get((s,te,v)); r='切る' if o and o['cut'] else '残す'; m=r==ans; ok+=m; ng+=(not m)
      cc['消' if ans=='切る' else '残'][0 if m else 1]+=1
      if not m: print('×',ans,'←',r,'|',s,str(ts(e['t0']))[:16],'|','対象外（線に触れる急落なし）' if not o else f"急落 {o['ctime']} {o['dr']:.1f} 戻し {o['up']:.1f} 前の転換 {bool(o['prev'])} H1 の山 {o['h1hi']}",'|',nt[:40].replace(chr(10),' '))
print('合う',ok,'合わない',ng,'| 消したいのうち 当たる',cc['消'][0],'外れ',cc['消'][1],'| 残すのうち 合う',cc['残'][0],'外れ',cc['残'][1])
