import sys,json,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/y2010.py').read().split("g=lambda t:")[0])
import datetime; g=lambda t:datetime.datetime.utcfromtimestamp(t*60).strftime('%m-%d %H:%M')
X=F['M15']; J=X.J.values
def ctlv(N,depth): return {s:np.array(X.J.values[ctl(X,s,N,depth=depth)])+15 for s in (1,-1)}
def swing_break(k=2):        # close beyond the last confirmed M15 swing against s (provisional turn)
    hi,lo,c=X.h.values,X.l.values,X.c.values; out={1:[],-1:[]}; lh=None; ll=None
    for i in range(k,len(X)):
        p=i-k
        if p>=k and hi[p]>=hi[p-k:p+k+1].max(): lh=hi[p]
        if p>=k and lo[p]<=lo[p-k:p+k+1].min(): ll=lo[p]
        if lh is not None and c[i]>lh and c[i-1]<=lh: out[1].append(J[i]+15)
        if ll is not None and c[i]<ll and c[i-1]>=ll: out[-1].append(J[i]+15)
    return {s:np.array(v) for s,v in out.items()}
H1=F['H1']; CT1={s:np.array(H1.J.values[ctl(H1,s,40)])+60 for s in (1,-1)}
EV={'M15 CTL(96,1ATR)':CT,'M15 CTL(48,0.6ATR)':ctlv(48,0.6),'M15 CTL(32,0.4ATR)':ctlv(32,0.4),'M15 ダウ転換':FL15,'M15 直近の山（谷）抜け':swing_break(),'H1 CTL':CT1}
marks=sorted([o for o in O if o['type'] in('pb','ps') and A0<=o['t1']<A1],key=lambda o:o['t1'])
print('▲▼ ごと：置いた足の終わり(te)から見て、一番近い出来事（時間、マイナス＝前）')
for o in marks:
    s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
    row=[]
    for k,E in EV.items():
        d=(E[s]-te)/60; d=d[(d>=-12)&(d<=4)]; row.append(f"{k.split('(')[0] if '(' not in k else k}:{d[np.argmin(abs(d))]:+.1f}h" if len(d) else f"{k}:-")
    print(('▲' if s>0 else '▼'),g(o['t1']),o.get('tf'),[w for w in (o.get('why') or []) if 'M15' in w or 'H1' in w],'|',' '.join(row))
print('\n窓（te の何時間前から te+?）ごとに拾える ▲▼ の数と、2010 の 1 日あたりの出来事の数（目線の向きだけ）')
days=(A1-A0)/1440
for k,E in EV.items():
    for lo,hi in ((-4,0.25),(-8,0.25),(-4,1),(-2,1)):
        n=0
        for o in marks:
            s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60); d=(E[s]-te)/60
            n+=((d>=lo)&(d<=hi)).any()
        tot=sum(((E[s]>=A0)&(E[s]<A1)).sum() for s in (1,-1))
        print(f'{k:22} 窓 {lo:+}〜{hi:+}h: {n}/{len(marks)}  （1日 {tot/days:.1f} 回）')
print('\n組み合わせ（どれか 1 つ、te の 4 時間前〜15 分後）')
def cov(keys,lo=-4,hi=0.25):
    n=0
    for o in marks:
        s=1 if o['type']=='pb' else -1; te=o['t1']+TFM.get(o.get('tf') or 'H1',60)
        n+=any((((EV[k][s]-te)/60>=lo)&((EV[k][s]-te)/60<=hi)).any() for k in keys)
    U={s:np.unique(np.concatenate([EV[k][s] for k in keys])) for s in (1,-1)}
    return n,sum(((U[s]>=A0)&(U[s]<A1)).sum() for s in (1,-1))/days
for keys in (['M15 CTL(96,1ATR)','M15 ダウ転換'],['M15 CTL(48,0.6ATR)','M15 ダウ転換'],['M15 CTL(32,0.4ATR)','M15 ダウ転換'],['M15 CTL(48,0.6ATR)','M15 ダウ転換','H1 CTL'],['M15 CTL(32,0.4ATR)','M15 ダウ転換','H1 CTL']):
    n,fq=cov(keys); print(' + '.join(keys),f': {n}/{len(marks)}（1日 {fq:.1f} 回）')
