"""1/2 V3 6 回目の決め方を、今までの答え 27 件（2・3・4 回目）と比べる。"""
import json,pickle,runpy,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl','rb'))
A={**json.load(open('db/v12345_ans2_20270102.json')),**json.load(open('db/v3rd_ans_20270102.json')),**json.load(open('db/v3_4_ans_20270102.json'))}
def m15(o):
    pb=o['v']*o['pb']; P=list(o.get('LW',{}).get('s3',[]))+[(o['tb'],pb,o['v']*o['lb'])]
    return sum(1 for t,p,l in P if abs(p-l)<=0.3*o['a4'])
ok=ng=0; seen=set()
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102_before_v3_4.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3' or (s,k) in seen: continue
      seen.add((s,k)); te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      nt=A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}",{}).get('note','')
      if '迷う' in nt or not nt: continue
      ans='切る' if '消したい' in nt else '残す'; o=O.get((s,te,v))
      if not o: print('－ 対象外（急落なし）',ans,s,str(ts(e['t0']))[:10]); ok+=(ans=='残す'); ng+=(ans=='切る'); continue
      c=m15(o); r='切る' if not (o['hl'] or o['dow'] or c>=3 or len(o['h1p'])>=3) else '残す'
      mm=r==ans; ok+=mm; ng+=(not mm)
      print('○' if mm else '×',ans,'←',r,'|',s,str(ts(e['t0']))[:10],'| 始まり',str(ts(o['st']))[:13],'急落',o['ctime'],'| H1切上',o['hl'],'ダウ',o['dow'],'M15点',c,'H1点',len(o['h1p']))
print('合う',ok,'合わない',ng)
