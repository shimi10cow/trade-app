"""1/2 V3：急落の安値から入りの底までの間に、どれだけ戻したか（買い：急落の安値からの一番高い所、ATR4）と、そこから底までの時間。答えと並べる。読むだけ。"""
import json,pickle,runpy,numpy as np,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3e.pkl','rb'))
SP='/tmp/claude-0/s/784052288241/scratchpad/'
A={}
for f in ['db/v12345_ans2_20270102.json','db/v3rd_ans_20270102.json','db/v3_4_ans_20270102.json','db/v3_5_ans_20270102.json']: A.update(json.load(open(f)))
rows=[]; seen=set(); MM={}
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102_before_v3_4.json','results/sel_dm_20270102_before_v3_5.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3' or (s,k) in seen: continue
      seen.add((s,k)); te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      nt=A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}",{}).get('note','')
      o=O.get((s,te,v))
      if not nt or '迷う' in nt or not o: continue
      ans='切る' if ('消したい' in nt or 'エンリーしたくない' in nt) else '残す'
      if s not in MM: MM[s]=pd.read_pickle(f'{SP}{s}_long_server.pkl').resample('15min').agg({'h':'max','l':'min'}).dropna()
      M=MM[s]; nk=e['nk']; col=M.h.values if v>0 else M.l.values; idx=None
      for of in (pd.Timedelta('-6h15min'),pd.Timedelta('-7h15min')):
          ix=M.index-of; j=ix.searchsorted(pd.Timestamp(nk['tn']*60,unit='s'))
          if j<len(col) and abs(col[j]-nk['pn'])<1e-7: idx=ix; break
      if idx is None: continue
      H=M.h.values if v>0 else -M.l.values
      icl=idx.searchsorted(pd.Timestamp(o['clt']*60,unit='s')); ib=idx.searchsorted(pd.Timestamp(nk['tb']*60,unit='s'))
      if ib<=icl+1: up=0.0; hrs=0.0
      else:
          kk=icl+int(np.argmax(H[icl:ib])); up=(H[kk]-v*o['clp'])/e['a4']; hrs=(ib-icl)/4
      rows.append((ans,round(up,2),round(hrs,1),s,str(ts(te))[:16]))
for r in sorted(rows,key=lambda r:r[1]): print(r)
