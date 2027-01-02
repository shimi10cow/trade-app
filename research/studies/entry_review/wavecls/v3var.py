import json,pickle,runpy,pandas as pd
G=runpy.run_path('wavecls/c4693.py'); L=G['L']; ts=lambda t: pd.Timestamp(int(t)*60,unit='s')
O=pickle.load(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/V3d.pkl','rb'))
A={**json.load(open('db/v12345_ans2_20270102.json')),**json.load(open('db/v3rd_ans_20270102.json'))}
X=[]
for f in ['results/sel_dm_20270102_before_v3rd.json','results/sel_dm_20270102.json']:
  for s,S in json.load(open(f)).items():
    for k,it in S.items():
      if it['item']!='V3': continue
      te,v=map(int,k.split(',')); e=next(e for e in L if e['_s']==s and e['te']==te and e['v']==v)
      nt=A.get(f"{s}-DWV3-{ts(e['t0']).strftime('%Y-%m-%d-%H%M')}",{}).get('note','')
      o=O.get((s,te,v))
      if o: X.append(('切る' if '消したい' in nt else '残す',o,s+' '+str(ts(e['t0']))[:10]))
def cnt(o,zn,ref,tol):
    a4=o['a4']; pb=o['v']*o['pb']; P=list(o.get('LW',{}).get(zn,[]))+[(o['tb'],pb,o['v']*o['lb'])]
    return sum(1 for t,p,l in P if abs(p-(l if ref=='線' else pb))<=tol*a4)
res=[]
for zn in ('m','s3','s2'):
  for ref in ('線','底'):
    for tol in (0.3,0.5):
      for useh1 in (True,False):
        r=[(a,('残す' if ((useh1 and (o['hl'] or o['dow'])) or cnt(o,zn,ref,tol)>=3) else '切る')) for a,o,_ in X]
        res.append((sum(a==b for a,b in r),sum(a==b=='切る' for a,b in r),zn,ref,tol,useh1))
for x in sorted(res,reverse=True)[:8]: print('合う',x[0],'/',len(X),'（消したい 4 件中',x[1],'）| ジグザグ',{'m':'入りと同じ','s3':'0.3ATR4','s2':'0.2ATR4'}[x[2]],'| 近さ',x[3],x[4],'ATR4 | H1 も使う',x[5])
b=sorted(res,reverse=True)[0]
for a,o,nm in X: print(a,nm,'| 数',cnt(o,b[2],b[3],b[4]),'| H1',o['hl'] or o['dow'])
