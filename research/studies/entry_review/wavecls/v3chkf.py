"""1/2 V3「急落の後の最初の M15 の転換だけ切る」を、今までの答え（2〜5 回目）と比べる。"""
import json,pickle,runpy,glob,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
F=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3f.pkl','rb'))
A={}
for f in ['db/v12345_ans2_20270102.json','db/v3rd_ans_20270102.json','db/v3_4_ans_20270102.json','db/v3_5_ans_20270102.json']: A.update(json.load(open(f)))
ok=ng=mz=0; seen=set(); rows=[]
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102_before_v3_4.json','results/sel_dm_20270102_before_v3_5.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3' or (s,k) in seen: continue
      seen.add((s,k)); te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      nt=A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}",{}).get('note','')
      if not nt: continue
      ans='切る' if '消したい' in nt else ('迷う' if '迷う' in nt else '残す')
      x=F.get((s,te,v)); r='切る' if x and x['cut'] else '残す'
      if ans=='迷う': mz+=1; print('△ 迷う ←',r,'|',s,str(ts(e['t0']))[:10],'|',nt[:50].replace(chr(10),' ')); continue
      m=r==ans; ok+=m; ng+=(not m)
      print('○' if m else '×',ans,'←',r,'|',s,str(ts(e['t0']))[:10],'| 最初の転換',str(ts(x['ft']))[:16] if x and x['ft'] else ('対象外' if not x else 'なし'),'入り',str(ts(te))[:16],'|',nt[:50].replace(chr(10),' '))
print('合う',ok,'合わない',ng,'迷う',mz)
