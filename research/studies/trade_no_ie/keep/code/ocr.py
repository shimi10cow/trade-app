import cv2,pytesseract,re,json,os,sys
from multiprocessing import Pool
os.environ['OMP_THREAD_LIMIT']='1'
D=sys.argv[1]
def o(g,wl=None,lang='eng',psm=7):
    g=cv2.resize(g,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    g=g.max(axis=2) if g.ndim==3 else g
    g=255-g; g=cv2.normalize(g,None,0,255,cv2.NORM_MINMAX)
    g=cv2.copyMakeBorder(g,20,20,20,20,cv2.BORDER_REPLICATE)
    c=f'--psm {psm}'
    if wl: c+=f' -c tessedit_char_whitelist={wl}'
    return pytesseract.image_to_string(g,lang=lang,config=c).strip()
def f(i):
    im=cv2.imread(f'{D}/trades/trade_{i:03d}.jpg'); r={'i':i}
    r['date']=o(im[62:96,0:225],lang='jpn')
    r['bal']=o(im[115:170,150:461],'0123456789,')
    r['day']=o(im[174:201,330:499],'0123456789,+-−')
    c=im[174:201,330:499].reshape(-1,3).astype(int); r['dred']=int(((c[:,2]-c[:,0])>60).sum()); r['dblue']=int(((c[:,0]-c[:,2])>60).sum())
    r['pair']=o(im[226:252,5:103],'ABCDEFGHIJKLMNOPQRSTUVWXYZ/')
    r['ax']=[o(im[y-9:y+9,443:490],'0123456789.') for y in (259,328,398,467)]
    r['cnt']=o(im[922:950,5:150],lang='jpn'); r['win']=o(im[922:950,357:395],'0123456789'); r['los']=o(im[922:950,472:508],'0123456789')
    r['n']=o(im[617:640,485:502],'0123456789',psm=10)
    rows=[]
    for k in range(6):
        y=644+int(round(k*43.8)); R=im[y+4:y+37]
        if R[:,5:100].max()<120: continue
        d=R[:,138:174]; 
        sg=R[:,418:434].max(axis=2)
        rows.append(dict(pair=o(R[:,5:103],'ABCDEFGHIJKLMNOPQRSTUVWXYZ/'),dir=o(R[:,136:176],lang='jpn'),lot=o(R[:,186:222],'0123456789.'),
          st=o(R[:,304:370],lang='jpn'),pl=o(R[:,395:506],'0123456789,+-−'),bg=[int(v) for v in R[2:5,110:130].reshape(-1,3).mean(0)]))
    r['rows']=rows
    return r
if __name__=='__main__':
    with Pool(4) as p: R=p.map(f,range(1,618),chunksize=8)
    json.dump(R,open('work/raw.json','w'),ensure_ascii=False)
