import sys,os,json,numpy as np,collections,datetime
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
exec(open('long20/hz2.py').read())
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
B=[o for o in json.load(open('db10/all.json'))['objs'] if o['type']=='b' and not o.get('no') and o.get('tf') in ('H4','D1','H1')]
P1=DW['H1']['piv']; PD=DW['D1']['piv']
C=collections.Counter(); ex=collections.defaultdict(list)
for o in B:
    a,b=sorted((o['t1'],o['t2'])); lo,hi=sorted((o['p1'],o['p2'])); t=int(o['rt']) if o.get('rt') and a<=o['rt']<=b+5*1440 else int(b)
    if not any(x<=a<=y for _,x,y in WIN): C['窓の外']+=1; continue
    A=A4[HJ.searchsorted(t,'right')-1]; ok=lambda p:lo-0.2*A<=p<=hi+0.2*A
    lab=None
    for v in (1,-1):
        for p,k in hz_new(v,t):
            if ok(p): lab=lab or f'直した{k}'
    if not lab:
        for nm,P,K in (('H4',P4,'H4'),('D1',PD,'D1'),('H1',P1,'H1')):
            Q=[r for r in P[:PK[K].searchsorted(t,'right')] if r[2]>=t-180*1440]
            for i,r in enumerate(Q[::-1]):
                if ok(r[3]):
                    # was it broken by close before t?
                    k0=HJ.searchsorted(r[2],'right'); j=HJ.searchsorted(t,'right')-1
                    brk=(Hc[k0:j+1]>r[3]).any() if r[1]>0 else (Hc[k0:j+1]<r[3]).any()
                    lab=f"{nm}の山谷（{'抜けた後' if brk else 'まだ抜けていない'}、{min(i,9)}個前）"; break
            if lab: break
    lab=lab or '山谷なし'
    C[lab]+=1; ex[lab].append(f"{o['tf']} {f(a)}〜{f(b)} {lo:.4f}-{hi:.4f}")
for k,n in C.most_common(): print(n,k, ex[k][:2])
