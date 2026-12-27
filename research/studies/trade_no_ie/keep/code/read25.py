import cv2,numpy as np,json,re,collections,pickle,os
os.environ['OMP_THREAD_LIMIT']='1'
import pytesseract
from multiprocessing import Pool
src=open('dig.py').read()
exec(src[src.index('def segs'):src.index('IM={i')])
nn=lambda A:(A-A.mean(1,keepdims=True))/(A.std(1,keepdims=True)+1e-6); nz=lambda A:(A-A.mean())/(A.std()+1e-6)
GR={'bal':'bal','day':'pl','pl':'pl','cnt':'cnt','win':'cnt','los':'cnt','n':'cnt','ax':'ax','lot':'lot'}
def fields(im,nrow):
    o={'bal':segs(im[115:170,150:461],25),'day':segs(im[174:201,330:495],12),'cnt':segs(im[922:950,46:78],9),'win':segs(im[922:950,358:395],9),'los':segs(im[922:950,472:508],9),'n':segs(im[617:640,476:503],9)}
    for k,y in enumerate((259,328,398,467)): o[f'ax{k}']=segs(im[y-9:y+9,443:490],6)
    for k in nrow:
        y=644+int(round(k*43.8)); R=im[y+4:y+37].min(axis=2); o[f'lot{k}']=segs(R[:,186:221],7); o[f'pl{k}']=segs(R[:,415:506],10)
    return o
base=lambda f:re.sub(r'\d','',f)
def train():
    D=json.load(open('work/dig.json')); par=[e for e in json.load(open('work/parsed.json')) if e['i']>=4]; X=collections.defaultdict(lambda:collections.defaultdict(list)); W=collections.defaultdict(lambda:collections.defaultdict(list))
    for e in par[::2]:
        i=e['i']; im=cv2.imread(f'data/trades/trade_{i:03d}.jpg'); F=fields(im,range(len(e['rows'])))
        for f,s in F.items():
            b=base(f); k=f[len(b):]; key=f'{b}({i}, {k})' if k else f'{b}({i},)'; t=D.get(key,['',0])[0]
            if b=='n': continue
            if b=='lot' and len(t)==3: s=s[:3]
            if len(t)==len(s):
                for c,z in zip(t,s): X[GR[b]][c].append(z[3].ravel())
        g=im.max(axis=2).astype(np.float32); gm=im.min(axis=2).astype(np.float32)
        for k,x in enumerate(e['rows']):
            y=644+int(round(k*43.8)); R=gm[y+4:y+37]; p='NASDAQ100' if 'NASD' in x[0] else x[0]
            if '?' not in p: W['pair'][p].append(nz(R[4:29,5:112]).ravel())
            if x[1] in 'SB': W['dir'][x[1]].append(nz(R[4:29,137:174]).ravel())
        p='NASDAQ100' if 'NASD' in e['pair'] else e['pair']
        if '?' not in p: W['title'][p].append(nz(g[226:252,5:100]).ravel())
    g=cv2.imread('data/trades/trade_035.jpg').min(axis=2).astype(np.float32); y=644+int(round(4*43.8)); W['pair']['EUR/AUD']=[nz(g[y+8:y+33,5:112]).ravel()]*5
    g=cv2.imread('data/trades/trade_414.jpg').max(axis=2).astype(np.float32); W['title']['EUR/AUD']=[nz(g[226:252,5:100]).ravel()]*5
    T={g:(list(d),nn(np.array([np.median(v,axis=0) for v in d.values()]))) for g,d in X.items()}
    V={g:(list(d),nn(np.array([np.median(v[:200],axis=0) for v in d.values()]))) for g,d in W.items()}
    pickle.dump((T,V),open('w25/tpl.pkl','wb'))
def best(V,v,shape):
    K,M=V; b=(-9,None); img=v.reshape(shape)
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            q=nz(np.roll(np.roll(img,dy,0),dx,1)).ravel(); s=M@q/len(q); j=s.argmax()
            if s[j]>b[0]: b=(float(s[j]),K[j],K)
    return b[1],b[0]
def rd(i):
    T,V=pickle.load(open('w25/tpl.pkl','rb')); im=cv2.imread(f'd25/trades/Trade_{i:04d}.jpg'); im=cv2.copyMakeBorder(im,OFF,200,0,0,cv2.BORDER_REPLICATE); g=im.max(axis=2).astype(np.float32)
    rows=[k for k in range(6) if g[644+int(round(k*43.8))+4:644+int(round(k*43.8))+37,5:100].max()>=120]
    r={'i':i,'rows':[]}; F=fields(im,rows); txt={}
    for f,s in F.items():
        K,M=T[GR[base(f)]]
        if not s: txt[f]='';continue
        S=nn(np.array([z[3].ravel() for z in s]))@M.T/M.shape[1]; txt[f]=''.join(K[j] for j,v in zip(S.argmax(1),S.max(1)) if v>.55)
    r.update({k:txt[k] for k in('bal','day','cnt','win','los','n')}); r['ax']=[txt[f'ax{k}'] for k in range(4)]
    c=im[174:201,330:495].reshape(-1,3).astype(int); r['dsg']=-1 if ((c[:,2]-c[:,0])>60).sum()>100 else 1 if ((c[:,0]-c[:,2])>60).sum()>100 else 0
    r['pair'],r['ps']=best(V['title'],g[226:252,5:100],(26,95))
    for k in rows:
        y=644+int(round(k*43.8)); R=im[y+4:y+37].min(axis=2).astype(np.float32); b,gr,rr=im[y+6:y+9,110:130].reshape(-1,3).mean(0)
        col='L' if rr>b+3 and rr>40 else 'W' if b>58 else 'O'; p,ps=best(V['pair'],R[4:29,5:112],(25,107)); d,ds=best(V['dir'],R[4:29,137:174],(25,37))
        L=txt[f'lot{k}'];Q=txt[f'pl{k}']; r['rows'].append([p,d,int(L[:3])/100 if len(L)>=3 else None,col,(int(Q) if col=='W' else -int(Q)) if Q and col!='O' else None,round(ps,2),round(ds,2)])
    r['date']=DT.get(i)
    if r['date']: return r
    q=255-cv2.resize(im[62:96,0:225].max(axis=2),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); r['date']=pytesseract.image_to_string(cv2.copyMakeBorder(q,20,20,20,20,cv2.BORDER_REPLICATE),lang='jpn',config='--psm 7').strip()
    return r
OFF=27
DT={r['i']:r['date'] for r in json.load(open('w25/raw.json'))} if os.path.exists('w25/raw.json') else {}
if __name__=='__main__':
    train()
    with Pool(4) as p: R=p.map(rd,range(1,612),chunksize=8)
    json.dump(R,open('w25/raw.json','w'),ensure_ascii=False)
    ok=sum(r['cnt'].isdigit() and r['win'].isdigit() and r['los'].isdigit() and int(r['cnt'])==int(r['win'])+int(r['los']) for r in R); print('cnt ok',ok,'/611')
    print('min pair score',min(x[5] for r in R for x in r['rows']),'dir',min(x[6] for r in R for x in r['rows']),collections.Counter(x[0] for r in R for x in r['rows']))
    print('low',[(r['i'],k,x) for r in R for k,x in enumerate(r['rows']) if x[5]<.8][:25])
    for i in(1,8,100,250,300,611): print(json.dumps(R[i-1],ensure_ascii=False))
    print('dates bad',[(r['i'],r['date']) for r in R if not re.search(r'\d+月\d+日',r['date'])])
