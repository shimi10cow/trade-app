import sys,os,json,numpy as np
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
exec(open('long20/hz2.py').read())
B=[o for o in json.load(open('db10/all.json'))['objs'] if o['type']=='b' and not o.get('no') and o.get('tf') in ('H4','D1','H1')]
def inwin(t): return any(a<=t<=b for _,a,b in WIN)
for nm,fn in (('今',hz_old),('直した',hz_new)):
    hit=0;tot=0;good=0;lv=0
    for o in B:
        a,b=sorted((o['t1'],o['t2'])); lo,hi=sorted((o['p1'],o['p2']))
        ts=[t for t in range(int(a),int(b),240) if inwin(t)]
        if not ts: continue
        for t in ts:
            A=A4[HJ.searchsorted(t,'right')-1]; L=[p for v in (1,-1) for p,k in fn(v,t)]
            tot+=1; hit+=any(lo-0.2*A<=p<=hi+0.2*A for p in L)
    # level-hours in windows that sit in some box alive at that time
    for _,a,b in WIN:
        for t in range(a,b,240):
            Bt=[o for o in B if min(o['t1'],o['t2'])<=t<=max(o['t1'],o['t2'])]
            if not Bt: continue
            A=A4[HJ.searchsorted(t,'right')-1]
            for v in (1,-1):
                for p,k in fn(v,t):
                    lv+=1; good+=any(min(o['p1'],o['p2'])-0.2*A<=p<=max(o['p1'],o['p2'])+0.2*A for o in Bt)
    print(f"{nm}: あなたの箱に自動の水平線が重なる {hit}/{tot} ({hit/tot:.0%})、自動の水平線のうち箱に重なる {good}/{lv} ({good/max(lv,1):.0%})、1 時点あたりの本数 {lv/max(1,sum(1 for _,a,b in WIN for t in range(a,b,240) if any(min(o['t1'],o['t2'])<=t<=max(o['t1'],o['t2']) for o in B))):.1f}")
