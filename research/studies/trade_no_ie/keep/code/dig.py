import cv2,numpy as np,json,re,collections
P=json.load(open('work/raw.json'))
def segs(g,hmin):
    g=g.max(axis=2) if g.ndim==3 else g
    g=cv2.resize(g,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
    if int(g.max())-int(np.median(g))<40: return []
    t=(int(np.median(g))+int(np.percentile(g,99.5)))/2
    b=(g>t).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(b)
    out=[]
    for k in range(1,n):
        x,y,w,h,a=s[k]
        if h<hmin*4 or a<30: continue
        c=(np.where(l[y:y+h,x:x+w]==k,g[y:y+h,x:x+w],0)).astype(np.float32)
        out.append((x,w,h,cv2.resize(c,(16,24),interpolation=cv2.INTER_AREA)))
    out.sort(key=lambda z:z[0]); return out
IM={i:cv2.imread(f'data/trades/trade_{i:03d}.jpg') for i in range(4,618)}
F=collections.defaultdict(list) # field -> (key, segs, ocr)
for r in P:
    i=r['i']
    if i<4: continue
    im=IM[i]
    F['bal'].append(((i,),segs(im[115:170,150:461],25),r['bal']))
    F['day'].append(((i,),segs(im[174:201,330:495],12),r['day']))
    m=re.search(r'(\d+)\s*/',r['cnt']); F['cnt'].append(((i,),segs(im[922:950,46:78],9),m[1] if m else ''))
    F['win'].append(((i,),segs(im[922:950,358:395],9),r['win'])); F['los'].append(((i,),segs(im[922:950,472:508],9),r['los']))
    F['n'].append(((i,),segs(im[617:640,476:503],9),r['n']))
    for k,y in enumerate((259,328,398,467)): F['ax'].append(((i,k),segs(im[y-9:y+9,443:490],6),r['ax'][k]))
    for k,x in enumerate(r['rows']):
        y=644+int(round(k*43.8)); R=im[y+4:y+37]
        F['lot'].append(((i,k),segs(R[:,186:221],7),x['lot'])); F['pl'].append(((i,k),segs(R[:,415:506],10),x['pl']))
res={}
grp={'bal':['bal'],'cnt':['cnt','win','los','n'],'ax':['ax'],'lot':['lot'],'pl':['pl','day']}
for g,fs in grp.items():
    X=[];Y=[];
    for f in fs:
        for key,s,o in F[f]:
            d=re.sub(r'\D','',o)
            if f=='lot': s=s[:3]; d=d[:3] if len(d)>=3 and re.match(r'\d\.?\d\d',o) and '.' in o else ''
            if len(d)==len(s) and d and f!='day': X+= [z[3].ravel() for z in s]; Y+=list(d)
    X=np.array(X);Y=np.array(Y);n=lambda A:(A-A.mean(1,keepdims=True))/(A.std(1,keepdims=True)+1e-6)
    X=n(X)
    for it in range(4):
        T={c:n(np.median(X[Y==c],axis=0)[None])[0] for c in '0123456789' if (Y==c).sum()>3}
        C=np.array([T[c] for c in T]); L=np.array(list(T)); S=X@C.T/X.shape[1]; Y2=L[S.argmax(1)]; ch=(Y2!=Y).mean(); Y=Y2
        print(g,it,len(Y),len(T),round(ch,4),end=' | ')
    print()
    for f in fs:
        for key,s,o in F[f]:
            if not s: res[f+str(key)]=('',0);continue
            A=n(np.array([z[3].ravel() for z in s])); S=A@C.T/A.shape[1]
            keep=S.max(1)>0.55
            res[f+str(key)]=(''.join(L[S.argmax(1)][keep]),float(S.max(1)[keep].min()) if keep.any() else 0)
json.dump(res,open('work/dig.json','w'))
# checks
ok=bad=0;B=[]
for i in range(4,618):
    c,w,l=[res[f'{f}({i},)'][0] for f in('cnt','win','los')]
    try: v=int(c)==int(w)+int(l)
    except: v=False
    ok+=v
    if not v:B.append((i,c,w,l))
print('cnt=win+los ok',ok,B[:20])
