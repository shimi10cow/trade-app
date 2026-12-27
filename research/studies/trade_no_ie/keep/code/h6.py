import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h5.py').read().split("o=[]\nLs=")[0].replace("; o=[]",""))
jm=np.arange(300,900); J=bwd('Asia/Tokyo',jm); J2=fwd('Asia/Tokyo',jm)
print('倍率・出口ごとの、入口の共通時刻(JST分) — 夏/冬べつ')
best=[]
ex=list(range(900,1021,5)); EX=bwd('America/New_York',ex); jx=list(range(1620,1900,15)); JX=bwd('Asia/Tokyo',jx); ALL=[('NY',e,EX[:,i]) for i,e in enumerate(ex)]+[('JST',e,JX[:,i]) for i,e in enumerate(jx)]
for sn,mk in(('夏',summer),('冬',~summer),('全',summer|True)):
    o=[]
    for nm,e,x in ALL:
        for L in np.arange(.7,.92,.01):
            for cst in(.5,1.):
                q=L*s[:,None]*(x[:,None]/J2-1)*1e4-cst; h=np.abs(q-z[:,None])<np.maximum(1.5,.03*np.abs(z))[:,None]; n=h[mk].sum(0); j=int(np.argmax(n)); o.append((int(n[j]),f'{jm[j]//60}:{jm[j]%60:02d}',nm,f'{e//60}:{e%60:02d}',round(float(L),2),cst))
    o.sort(key=lambda t:-t[0]); print(sn,mk.sum(),o[:8])
for L,cst in((.83,.8),(.8,.8)):
  print('L',L)
  for i in range(len(g)):
    q=L*s[i]*(EX[i,-1]/J2[i]-1)*1e4-cst; h=jm[np.abs(q-z[i])<max(1.,.012*abs(z[i]))]; seg=[]
    for a in h:
        if seg and a-seg[-1][1]<=8: seg[-1][1]=a
        else: seg.append([a,a])
    if L==.83: print(str(g.date[i])[2:],'月火水木金'[g.date[i].weekday()],'夏' if summer[i] else '冬',round(z[i],1),'7時',round(q[120],1),'8時',round(q[180],1),'9時',round(q[240],1),[f'{a//60}:{a%60:02d}-{c_//60}:{c_%60:02d}' for a,c_ in seg][:8])
