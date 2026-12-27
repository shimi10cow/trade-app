"""12/25: score a line set against your spot check comments: bad lines should be gone, good lines should stay (same 1st point, 2nd point within 1 bar)."""
import json,sys
W={'H1':60*4,'H4':240*4}
B={(2,2),(2,3),(5,2),(7,1),(8,1),(8,4),(9,2),(9,3)}; SKIP={(4,4),(14,1),(6,1)}
C=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/check/check_20261225_spot19.json'))['look']
D={nm:json.load(open(sys.argv[1].format(nm))) for nm in ('ptl','ctl')}
gok=bok=gn=bn=0; miss=[]
for i,x in enumerate(C,1):
    if i not in (1,2,3,4,5,6,7,8,9,14,18): continue
    for q in x['lns']:
        k=(i,q['n'])
        if k in SKIP: continue
        tf=q['tf']; has=any((r[5]-r[3])*(q['pb']-q['pa'])>0 and r[2]==q['ta'] and abs(r[4]-q['tb'])<=W[tf] for nm in D for r in D[nm][tf])
        if k in B: bn+=1; bok+=not has; (has and miss.append(f'悪が残る{k}'))
        else: gn+=1; gok+=has; (not has and miss.append(f'良が消える{k}'))
print(f'いらない線が消えた {bok}/{bn}・要る線が残った {gok}/{gn}',' '.join(miss))
