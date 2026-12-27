import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('h2.py').read().split("o=[]\nfor en")[0])
P=g.e8.values; tl=(g.day_start_balance*.2/1e6/g.lot).values; u=g.uj.values
o=[]
for al in(0,1):
  for be in(-1,0,1,2):
    for ga in(-1,0,1):
      F=tl**al*(25000/P)**be*(150/u)**ga; yy=y/F   # y = k*F*move - c
      for en,(em,E) in W.items():
        for i,a in enumerate(em):
          if (en=='NY' and not -480<=a<=-240) or (en!='NY' and not 360<=a<=600): continue
          for xn,(xm,X) in W.items():
            M=s[:,None]*(X-E[:,[i]]); 
            ok_=np.isfinite(M).all(0)
            big=np.abs(yy)>150; k=np.median(yy[big][:,None]/np.where(np.abs(M[big])<20,np.nan,M[big]),axis=0); k=np.where(np.isfinite(k)&(k>.6)&(k<1.8),k,1)
            for kk,kn in((k,'k'),(np.ones_like(k),'1')):
              e=np.abs(M*kk-3-yy[:,None]); n=(e<np.maximum(8,.04*np.abs(yy))[:,None]).sum(0); md=np.median(e,0); j=int(np.argmax(n-md/1000)); o.append((int(n[j]),round(float(md[j]),1),en,a/60,xn,xm[j]/60,f'ロット{al} 価格{be} 為替{ga}',round(float(kk[j]),3)))
o=sorted(set(o),key=lambda t:(-t[0],t[1])); print(*o[:15],sep='\n'); print('誤差順'); o.sort(key=lambda t:t[1]); print(*o[:8],sep='\n')
