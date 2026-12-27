import sys,collections
res={}
for mode in ('last','rm'):
    sys.argv=['x',mode,'1.0']
    src=open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0]
    exec(src)
    E=[]; USED.clear()
    for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
    ent=[e for e in E if e['trig'] not in('失敗','時間切れ')]
    res[mode]={o['id']:[e for e in ent if e['v']==(1 if o['type']=='pb' else -1) and e['t0']-4*60<=o['t1']<=e['te']+8*60] for o in M}
lost=[o for o in M if res['last'][o['id']] and not res['rm'][o['id']]]
print('失った印',len(lost))
for o in lost:
    e=res['last'][o['id']][0]; br=f"{e['line']} 押しの始まり {f(e['t0'])} → {f(e['te'])}"
    print(' ',f(o['t1']),o['type'],o.get('why'),'|',br)
