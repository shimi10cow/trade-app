import sys,os,json,numpy as np,collections,datetime
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
exec(open('long20/hz2.py').read())
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
B=[o for o in json.load(open('db10/all.json'))['objs'] if o['type']=='b' and not o.get('no') and o.get('tf') in ('H4','D1','H1')]
P1=DW['H1']['piv']; PD=DW['D1']['piv']
C=collections.Counter(); ex=collections.defaultdict(list)
for o in B:
    t=int(o.get('rt') or max(o['t1'],o['t2'])); a,b=sorted((o['t1'],o['t2'])); lo,hi=sorted((o['p1'],o['p2']))
    if not any(x<=t<=y for _,x,y in WIN): C['窓の外']+=1; continue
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
print('---- 山谷なしの箱に、自動の推進TL・調整TL が通っているか')
CC=collections.Counter()
for o in B:
    t=int(o.get('rt') or max(o['t1'],o['t2'])); lo,hi=sorted((o['p1'],o['p2']))
    if not any(x<=t<=y for _,x,y in WIN): continue
    A=A4[HJ.searchsorted(t,'right')-1]; ok=lambda p:lo-0.2*A<=p<=hi+0.2*A
    if any(ok(p) for v in (1,-1) for p,k in hz_new(v,t)): continue
    if any(ok(r[3]) for nm,P,K in (('H4',P4,'H4'),('D1',PD,'D1'),('H1',P1,'H1')) for r in P[:PK[K].searchsorted(t,'right')] if r[2]>=t-180*1440): continue
    lab='なし'
    for tf in ('D1','H4','H1'):
        for nm,S_ in (('推進TL',PT),('調整TL',CT)):
            if any(r[0]<=t<r[1] and ok(lv_at(r,t)) for r in S_[tf]): lab=f'{nm} {tf}'; break
        if lab!='なし': break
    CC[lab]+=1
print(CC)
print('---- 山谷なしの箱：期間の制限なしで一番近い山谷')
CC=collections.Counter()
for o in B:
    t=int(o.get('rt') or max(o['t1'],o['t2'])); a,b=sorted((o['t1'],o['t2'])); lo,hi=sorted((o['p1'],o['p2']))
    if not any(x<=t<=y for _,x,y in WIN): continue
    A=A4[HJ.searchsorted(t,'right')-1]; ok=lambda p:lo-0.2*A<=p<=hi+0.2*A
    if any(ok(p) for v in (1,-1) for p,k in hz_new(v,t)): continue
    if any(ok(r[3]) for nm,P,K in (('H4',P4,'H4'),('D1',PD,'D1'),('H1',P1,'H1')) for r in P[:PK[K].searchsorted(t,'right')] if r[2]>=t-180*1440): continue
    best=None
    for nm,P,K in (('D1',PD,'D1'),('H4',P4,'H4')):
        for r in P[:PK[K].searchsorted(t,'right')]:
            d=max(lo-r[3],r[3]-hi,0)/A
            if best is None or d<best[0]: best=(d,nm,r)
    d,nm,r=best; age=(t-r[2])/1440
    k='0.2ATR以内' if d<=0.2 else ('1ATR以内' if d<=1 else '遠い')
    CC[(k,'180日より古い' if age>180 else '180日以内')]+=1
    if len(CC)<=6 or d>1: print(f"{o['tf']} 箱 {f(a)}〜{f(b)} {lo:.4f}-{hi:.4f} 描いた{f(t)} → 近い {nm} {f(r[2])} {r[3]:.4f}（{d:.1f}ATR、{age:.0f}日前）")
print(CC)
