"""12/25: compare the current H4 propulsion TL (今, grey dashed) with the new one (新, H4 green) where the entries differ"""
exec(open("tlu.py").read().split("R=[]")[0])
import datetime
OLD=json.load(open('hx_HZX=10.json')); NEW=json.load(open('p4g_VIEW_any_PTF.json'))
PO=PT['H4']; PN=json.load(open('ptl4g.json'))['H4']
def has(K,e): return any(x['v']==e['v'] and abs(x['te']-e['te'])<=120 for x in K)
on=[('新',e) for e in NEW if not has(OLD,e)]; oo=[('今',e) for e in OLD if not has(NEW,e)]
ev=sorted(on+oo,key=lambda x:x[1]['te'])
# group: same side within 2 days
G=[]
for w,e in ev:
    if G and G[-1][-1][1]['v']==e['v'] and e['te']-G[-1][-1][1]['te']<=2*1440: G[-1].append((w,e))
    else: G.append([(w,e)])
J,h,l,c,A4_,L=BAR['H4']
def alive(r,t): return r[0]<=t<r[1] and not(r[7] and r[7]<=t)
look=[]
for n,g in enumerate(G,1):
    w0,e0=g[0]; v=e0['v']; t0=e0['t0']; te=g[-1][1]['te']
    k=J.searchsorted(te); a=A4_[k]; px=c[k]
    def near(rows):
        cand=[]
        for r in rows:
            if r[6]!=v or not (r[0]-1440<=te<r[1]+1440): continue
            val=LV('H4',r[2],r[3],r[4],r[5],te); cand.append((abs(val-px)/a,r))
        cand.sort(key=lambda x:x[0]); return [r for d,r in cand[:2] if d<=4]
    lo,ln_=near(PO),near(PN)
    lns=[]
    for i,r in enumerate(lo,1): lns.append(dict(n=i,k='old',lab=f'今{i}',tf='H4',ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+2*1440),br=r[7] or 0))
    for i,r in enumerate(ln_,1): lns.append(dict(n=10+i,k='ptl',lab=f'新{i}',tf='H4',ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],te+2*1440),br=r[7] or 0))
    who=sorted(set(w for w,_ in g)); side='買' if v>0 else '売'
    ents=' / '.join(f"{w}の線だけ {f(e['te'])} に{side}" for w,e in g)
    q=(f"比較 {n}（H4 推進TL・{side}）：{ents}。灰色の点線＝今の線、緑＝新しい線（例 1〜6 の答えから作った線）。"
       f"見てほしい所：① この時点で、どちらの線が正しい（あなたならどの線を見る）？ ② 割れている／まだ生きているの判断はどちらが合っている？ ③ このエントリーは入る？見送る？")
    marks=[dict(t=e['te']-15,p=float(px),txt=f"{w}だけ入る") for w,e in g]
    rows=[dict(k='質問',c=[dict(t=q,s='w')]),dict(k='今の線（灰色）',c=[dict(t=f"今{i}: {f(r[2])}→{f(r[4])} "+(f'割れ {f(r[7])}' if r[7] else '割れていない'),s='g') for i,r in enumerate(lo,1)] or [dict(t='近くに今の線なし',s='g')]),
          dict(k='新しい線（緑）',c=[dict(t=f"新{i}: {f(r[2])}→{f(r[4])} 使えるのは {f(r[0])} から・"+(f'割れ {f(r[7])}' if r[7] else '割れていない'),s='g') for i,r in enumerate(ln_,1)] or [dict(t='近くに新しい線なし',s='g')])]
    look.append(dict(id=f"EURUSD-Q{t0}e{g[-1][1]['te']}c",t=int(te+12*60),s=int(v),when=f"比較 {n}",kind=f"推進TL 比較 {n}（{'・'.join(who)}だけ入る）",q=q,text=q,items=[],marks=marks,lns=lns,pts=rows,
        ln=dict(ta=t0,pa=0,tb=t0,pb=0,t0=t0,t1=t0,br=0,pk='-',tf='H4',dow=True)))
    print(n,side,ents,'今',len(lo),'新',len(ln_))
D=json.load(open('review/data/check_EURUSD.json')); D['look']=look
json.dump(D,open('review/data/check_EURUSD.json','w'),ensure_ascii=False)
