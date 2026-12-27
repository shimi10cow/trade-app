# 2026/12 daily candles from chart screenshots (last trade per day)
from PIL import Image; import numpy as np
im=np.array(Image.open('data/trades/trade_615.jpg').convert('RGB')).astype(int)[245:475,0:440]
r,g,b=im[...,0],im[...,1],im[...,2]
gr=(g>120)&(r<90)&(b<160)&(g-b>10); rd=(r>170)&(g<90)&(b<110)
y1,p1,y2,p2=259-245,162.93,467-245,155.97; pr=lambda y:p1+(y-y1)*(p2-p1)/(y2-y1)
m=gr|rd; col=m.sum(0); xs=[]; s=None
for x in range(440):
    if col[x]>0 and s is None: s=x
    if (col[x]==0 or x==439) and s is not None:
        if x-s>=4: xs.append((s,x))
        s=None
print(len(xs))
for a,z in xs[-14:]:
    w=m[:,a:z].sum(1); f=np.where(w>=.7*(z-a))[0]; 
    if not len(f): continue
    G=gr[:,a:z].sum()>rd[:,a:z].sum(); t,bm=pr(f[0]-.5),pr(f[-1]+.5); print(a,'陽' if G else '陰','終値',round(t if G else bm,2),'始値',round(bm if G else t,2))
