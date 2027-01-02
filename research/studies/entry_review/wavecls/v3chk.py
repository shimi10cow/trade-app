"""1/2 V3 の決め方を、今までの答え（2 回目・3 回目の V3）と比べる。引数：pkl のパス。"""
import json,pickle,runpy,sys,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open(sys.argv[1],'rb'))
A={**json.load(open('db/v12345_ans2_20270102.json')),**json.load(open('db/v3rd_ans_20270102.json'))}
ok=ng=0
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3': continue
      te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      id_=f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}"; nt=A.get(id_,{}).get('note','')
      ans='切る' if '消したい' in nt else '残す'; o=O.get((s,te,v))
      if not o: continue
      r='切る' if o['cut'] else '残す'; m=r==ans; ok+=m; ng+=(not m)
      print('○' if m else '×',ans,'←',r,'|',s,id_[-15:],'| H1切上',o['hl'],'H1ダウ',o['dow'],'線の近くの安値',o['n3'],'|',nt[:30].replace(chr(10),' '))
print('合う',ok,'合わない',ng)
