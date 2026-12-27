"""12/25: check list — only what to look at. A: a line redrawn from the same 1st point after the older one broke. B: a 2nd point with a more outward bar right next to it.
Fresh years never used for the rules (2006, 2012, 2019)."""
import json,datetime,random,sys,numpy as np,pandas as pd
sys.path.insert(0,'.'); from rvlib import server_to_jst_min
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
fy=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%Y-%m-%d %H:%M')
jm=lambda s:int(datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.UTC).timestamp()//60)
YRS=[(jm('2006-01-01'),jm('2007-01-01')),(jm('2012-01-01'),jm('2013-01-01')),(jm('2019-01-01'),jm('2020-01-01'))]
m=pd.read_pickle('EURUSD_long_server.pkl'); FR={}
for tf,rule in (('H1','1h'),('H4','4h')):
    Y=m.resample(rule).agg({'h':'max','l':'min','c':'last'}).dropna(); J=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index)))
    pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values; FR[tf]=(J,Y.h.values,Y.l.values,A)
P={tf:{r[2] for r in json.load(open(f'review/data/dow_EURUSD_{tf}.json'))['piv']} for tf in ('H1','H4')}
D={nm:json.load(open(f'gfd_{nm}.json')) for nm in ('ptl','ctl')}
K=lambda nm:'調整TL' if nm=='ctl' else '推進TL'
def ln(n,nm,tf,r,t,k=None): return dict(n=n,k=k or nm,tf=tf,ta=r[2],pa=r[3],tb=r[4],pb=r[5],t0=min(r[0],t),t1=max(r[1],t),br=r[7])
val=lambda r,t,J:r[3]+(r[5]-r[3])*(J.searchsorted(t,'right')-1-(J.searchsorted(r[2],'right')-1))/max(1,(J.searchsorted(r[4],'right')-1)-(J.searchsorted(r[2],'right')-1))
random.seed(1225); out=[]
for tf in ('H4','H1'):
    J,H,L,A=FR[tf]; bar={'H1':60,'H4':240}[tf]
    # A: redrawn after the break
    cA=[]
    for nm in D:
        R=D[nm][tf]; by={}
        for r in R: by.setdefault((r[2],r[5]>r[3]),[]).append(r)
        for g in by.values():
            g.sort(key=lambda r:r[0])
            for p,q in zip(g,g[1:]):
                if p[7] and p[7]<=q[0]<=p[7]+5*1440 and any(a<=q[0]<b for a,b in YRS): cA.append((nm,p,q))
    random.shuffle(cA); pick=[]
    for x in cA:
        if all(abs(x[2][0]-y[2][0])>20*1440 for y in pick) and sum(1 for y in pick if any(a<=y[2][0]<b and a<=x[2][0]<b for a,b in YRS))<2: pick.append(x)
        if len(pick)==5: break
    for nm,p,q in sorted(pick,key=lambda x:x[2][0]):
        t=q[0]+3*bar; out.append(dict(id=f"EURUSD-R{tf}{q[0]}",t=t,s=1,kind=f"割れた後の引き直し（{tf}）",
          q=f"見てほしい所：(1) {K(nm)} {f(p[2])}→{f(p[4])} が {f(p[7])} に割れた後、同じ 1 点目から (2) {f(q[2])}→{f(q[4])} を引き直した。(2) は要る？ 割れを認めて終わりにする？ 引くなら 1 点目・2 点目はどこ？ 線は押すと動かせます（動かした線・新しく引いた線は残ります）。",
          items=[],lns=[ln(1,nm,tf,p,t),ln(2,nm,tf,q,t)],
          marks=[dict(t=p[7]-bar,p=round(val(p,p[7]-bar,J),5),txt='ここで割れた'),dict(t=q[4],p=q[5],txt='引き直した 2 点目')],
          ln=dict(ta=t,pa=0,tb=t,pb=0,t0=t,t1=t,br=0,pk='-',tf=tf)))
    # B: a more outward bar right next to the 2nd point
    cB=[]
    for nm in D:
        for r in D[nm][tf]:
            if r[4] not in P[tf] or not any(a<=r[0]<b for a,b in YRS): continue
            a=J.searchsorted(r[2],'right')-1; b=J.searchsorted(r[4],'right')-1; up=r[5]>r[3]; y=L if up else -H; s=1 if up else -1
            if b-a<6: continue
            sl=(y[b]-y[a])/(b-a); best=None
            for i in list(range(b-3,b))+list(range(b+1,b+4)):
                if i<=a+2 or i>=len(J) or J[i]>=r[0]: continue
                sh=(y[a]+sl*(i-a)-y[i])/A[i]
                if sh>=0.15 and (best is None or sh>best[1]): best=(i,sh)
            if best: cB.append((nm,r,best))
    random.shuffle(cB); pick=[]
    for x in cB:
        if all(abs(x[1][0]-y[1][0])>20*1440 for y in pick) and sum(1 for y in pick if any(a<=y[1][0]<b and a<=x[1][0]<b for a,b in YRS))<2: pick.append(x)
        if len(pick)==5: break
    for nm,r,(i,sh) in sorted(pick,key=lambda x:x[1][0]):
        up=r[5]>r[3]; pi=float(L[i] if up else H[i]); t=r[0]+3*bar; alt=[r[0],r[1],r[2],r[3],int(J[i]),pi,0,0]
        out.append(dict(id=f"EURUSD-P{tf}{r[0]}",t=t,s=1,kind=f"2 点目の場所（{tf}）",
          q=f"見てほしい所：(1) {K(nm)} {f(r[2])}→{f(r[4])}（2 点目はダウの点）。すぐ横の {f(int(J[i]))} の方が {sh:.1f}ATR 外側（灰色の点線）。どちらで引く？ 線は押すと動かせます（動かした線・新しく引いた線は残ります）。",
          items=[],lns=[ln(1,nm,tf,r,t),ln(2,nm,tf,alt,t,'alt')],
          marks=[dict(t=r[4],p=r[5],txt='今の 2 点目'),dict(t=int(J[i]),p=round(pi,5),txt='こっちの方が外側？')],
          ln=dict(ta=t,pa=0,tb=t,pb=0,t0=t,t1=t,br=0,pk='-',tf=tf)))
out.sort(key=lambda x:x['t'])
for x in out: print(fy(x['t']),x['kind'],x['q'][:90])
p='review/data/check_EURUSD.json'; Jj=json.load(open(p)); Jj['look']=out; json.dump(Jj,open(p,'w'),ensure_ascii=False); print(len(out))
