"""12/25: score a candidate dump (DUMP=...) against every answered item.
入る item: matched if the auto enters the same side within te-2h..te+2h. 見送る item: matched if the auto does NOT enter within te-1h..te+1h."""
import json,sys,datetime,os
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
K=json.load(open(sys.argv[1]))
ok={1:0,0:0}; n={1:0,0:0}; bad=[]
for x in L:
    if x['label'] is None: continue
    w=int(os.environ.get('W','120')) if x['label']==1 else 60
    hit=any(e['v']==x['v'] and abs(e['te']-x['te'])<=w for e in K)
    good=hit if x['label']==1 else not hit
    n[x['label']]+=1; ok[x['label']]+=good
    if not good: bad.append(('入るのに出ない' if x['label']==1 else '見送るのに出る')+' '+f(x['te']))
yr=sum(1 for e in K)/1.8
print(f"入る {ok[1]}/{n[1]}  見送る {ok[0]}/{n[0]}  候補 {yr:.0f}/年")
for b in bad: print('  ',b)
