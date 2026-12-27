"""12/25 A1: 20 candidates you did not take (stage 2/3 with the new lines: area D1+H4+H1, the pullback's correction TL H4/H1, trigger v3).
Each item shows only: the area line it touched, the pullback's correction TL, where it touched and where it would enter."""
import sys,os,json,random,datetime
os.environ['REC']='1'; sys.argv=['x','D1,H4,H1']
exec(open('long20/cand_v6.py').read().split("yrs=sum((b-a)")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
fy=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%Y-%m-%d %H:%M')
def touched(v,t,a4):
    i=MJ.searchsorted(t,'right')-1; x=(Ml if v>0 else Mh)[i-3:i+1]; x=x.min() if v>0 else x.max(); out=[]
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440]; lows=[r for r in P if r[1]==-v]
    if lows and abs(x-lows[-1][3])<=0.3*a4: out.append(('砦',None,lows[-1]))
    for p,k in levels(v,t):
        if k=='前の高値' and abs(x-p)<=0.3*a4:
            rr=[q for q in P4[:PK['H4'].searchsorted(t,'right')] if q[1]==v and abs(q[3]-p)<1e-9]
            if rr: out.append(('前の高値',None,rr[-1]))
    seen=set()
    for tf in AREA:
        for r in PT[tf]:
            if (r[2],r[4]) in seen: continue
            if r[6]==v and r[0]<=t<r[1] and (not r[7] or r[7]>t) and abs(x-lv_at(r,t))<=0.3*a4: out.append(('推進TL '+tf,tf,r)); seen.add((r[2],r[4]))
    return x,out
E_=[]; USED.clear()
for name,a,b in WIN: E_+=episodes(lambda n,t:uview(t),name,a,b)
ent=[e for e in E_ if e['trig'] not in('失敗','時間切れ') and ct_ok(e['v'],e['te'],'H4',e['t0']) and ct_ok(e['v'],e['te'],'H1',e['t0'])]
mk=[(1 if o['type']=='pb' else -1,o['t1']) for o in M]
no=[e for e in ent if not any(abs(t-e['te'])<=2*1440 for s,t in mk)]
print('候補',len(ent),'入らなかった（印から2日以上離れた）',len(no),{n:sum(1 for e in no if a<=e['t0']<=b) for n,a,b in WIN})
random.seed(1225); random.shuffle(no); pick=[]
for e in no:
    if all(abs(e['t0']-p['t0'])>5*1440 for p in pick): pick.append(e)
    if len(pick)==20: break
out=[]
for e in sorted(pick,key=lambda e:e['t0']):
    v=e['v']; x,hit=touched(v,e['t0'],e['a4']); lns=[]; n=0; desc=[]
    for k,tf,r in hit:
        n+=1
        if tf: lns.append(dict(n=n,k='ptl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],e['te']+180),br=r[7])); desc.append(f"({n}) {k} {f(r[2])}→{f(r[4])}")
        else: lns.append(dict(n=n,k='hz',tf='H4',ta=r[2],pa=r[3],tb=e['te'],pb=r[3],t0=r[2],t1=e['te']+180,br=0)); desc.append(f"({n}) {('前の安値' if v<0 else k) if k=='前の高値' else k} {f(r[2])} の{('安値' if v>0 else '高値') if k=='砦' else ('高値' if v>0 else '安値')}")
    for tf in ('H4','H1'):
        C=[r for r in CT[tf] if r[6]==v and r[0]<=e['te'] and r[2]>=e['t0']-BACK[tf]]
        if C:
            r=max(C,key=lambda r:r[0]); n+=1
            lns.append(dict(n=n,k='ctl',tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=r[0],t1=max(r[1],e['te']+180),br=r[7])); desc.append(f"({n}) 調整TL {tf} {f(r[2])}→{f(r[4])}{'（抜けた）' if r[7] and r[7]<=e['te'] else ''}")
    j=MJ.searchsorted(e['te'],'right')-1
    q=(f"見てほしい所：自動はここで{'買い' if v>0 else '売り'}に入る（あなたは入っていない）。{' / '.join(desc)}。"
       f"エリアに触れた {f(e['t0'])} → M15 の{'戻り高値' if v>0 else '押し安値'}抜けで入る {f(e['te'])}。入らない理由を一言（エリア・調整・きっかけ・目線のどれか）。線は押すと動かせます。")
    out.append(dict(id=f"EURUSD-Q{e['t0']}",t=int(e['te'])+120,s=v,kind=f"入らなかった候補（{'買' if v>0 else '売'}）",q=q,text=q,items=[],lns=lns,
        marks=[dict(t=int(e['t0']),p=round(float(x),5),txt='エリアに触れた'),dict(t=int(e['te'])-15,p=round(float(Mc[j]),5),txt='ここで入る')],
        ln=dict(ta=e['te'],pa=0,tb=e['te'],pb=0,t0=e['te'],t1=e['te'],br=0,pk='-',tf='H1',dow=True)))
    print(fy(e['t0']),'買' if v>0 else '売',' / '.join(desc))
p='review/data/check_EURUSD.json'; J=json.load(open(p)); J['look']=out; json.dump(J,open(p,'w'),ensure_ascii=False); print(len(out))
