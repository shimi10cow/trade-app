import cv2,numpy as np,json,re,collections,pickle
D=json.load(open('work/dig.json'));raw={r['i']:r for r in json.load(open('work/raw.json'))};par={e['i']:e for e in json.load(open('work/parsed.json'))}
P9=['USD/JPY','EUR/USD','GBP/USD','AUD/USD','USD/CHF','EUR/GBP','EUR/JPY','GBP/JPY']
def axis(i,pair):
    v=[]
    for k in range(4):
        s=D[f'ax({i}, {k})'][0]
        v.append(s)
    return v
out=[];nc=collections.Counter()
for i in range(4,618):
    im=cv2.imread(f'data/trades/trade_{i:03d}.jpg')[252:482,4:440].astype(int); B,G,R=im[...,0],im[...,1],im[...,2]
    red=(R>150)&(G<130)&(B<130)&(R-G>70); grn=(G>105)&(R<90)&(G-R>50)&(G-B>5)
    cy=(B>170)&(G>140)&(R<110); org=(R>190)&(G>110)&(G<180)&(B<110)
    red&=~org; grn&=~cy
    can=red|grn
    # fit grid: last candle x≈434-4, spacing s
    prof=can.sum(0).astype(float)
    best=max(((sum(prof[int(round(x0-s*k))] for k in range(44) if x0-s*k>=0)),s,x0) for s in np.arange(9.6,10.0,.01) for x0 in np.arange(427,432,.5))
    _,s,x0=best
    C=[]
    for k in range(44):
        x=int(round(x0-s*k))
        if x<1: break
        w=can[:,max(0,x-1):x+2].sum(1)>0; ys=np.where(w)[0]
        if len(ys)==0: C.append(None);continue
        side=(can[:,max(0,x-3)]&can[:,min(435,x+3)]) ; yb=np.where(side)[0]
        if len(yb)==0: yb=np.where(can[:,max(0,x-2)]|can[:,min(435,x+2)])[0]
        if len(yb)==0: yb=ys[:1]
        g=grn[:,max(0,x-3):x+4].sum()>=red[:,max(0,x-3):x+4].sum()
        C.append((int(ys[0]),int(ys[-1]),int(yb[0]),int(yb[-1]),bool(g)))
    M=[]
    for mask,nm in ((cy,'B'),(org,'S')):
        n,l,st,ce=cv2.connectedComponentsWithStats(mask.astype(np.uint8))
        for q in range(1,n):
            if st[q][4]>=15: M.append((nm,round((x0-ce[q][0])/s,2),int(ce[q][1]),int(st[q][4])))
    out.append(dict(i=i,d=par[i]['d'],pair=raw[i]['pair'],ax=axis(i,''),s=round(s,2),x0=x0,C=C,M=M))
    nc[(round(s,2),x0,len(C))]+=1
pickle.dump(out,open('work/ch.pkl','wb')); print(nc.most_common(12)); print(collections.Counter(o['pair'] for o in out))
print(out[296])
