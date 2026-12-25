"""12/25: score a line set against your answers on the 20-item point check."""
import json,sys
W={'H1':60,'H4':240}
C=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/check/check_20261225_point20.json'))['look']
D={nm:json.load(open(sys.argv[1].format(nm))) for nm in ('ptl','ctl')}
R={2:0,5:1,6:0,7:0,12:1,13:1,14:1,15:1,16:1,19:1}; Pout={1,4,9,10,11,17,18}; Pkeep={3}
has=lambda tf,ta,tb,up:any(r[2]==ta and abs(r[4]-tb)<=W[tf] and (r[5]>r[3])==up for nm in D for r in D[nm][tf])
ok=0;n=0;bad=[]
for i,x in enumerate(C,1):
    tf=x['lns'][0]['tf']
    if i in R:
        q=x['lns'][1]; h=has(tf,q['ta'],q['tb'],q['pb']>q['pa']); n+=1; g=(h==bool(R[i])); ok+=g; g or bad.append(f"引き直し#{i}")
    elif i in Pout or i in Pkeep:
        o,al=x['lns']; up=o['pb']>o['pa']; h=has(tf,al['ta'],al['tb'],up) or (i==1 and has(tf,o['ta'],18950100,up)); ho=has(tf,o['ta'],o['tb'],up)
        n+=1; g=(h and not ho) if i in Pout else (ho and not h); ok+=g; g or bad.append(f"2点目#{i}")
print(f'見本20の答えと合う {ok}/{n}',' '.join(bad))
