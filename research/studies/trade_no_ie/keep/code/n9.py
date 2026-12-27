from n1 import *; import warnings; warnings.simplefilter('ignore')
def fit(legs,z,I,O,seed=0,top=4):
    q=np.concatenate([l[3] for l in legs]); q=np.random.default_rng(seed).permutation(q) if seed else q
    V=grid(legs,z,np.array(I)).astype(float); X=grid(legs,z,np.array(O)).astype(float); B=[]
    for i,a in enumerate(I):
        e=X-V[:,[i]]-q[:,None]; med=np.nanmedian(e,axis=0); mx=np.nanmean(np.minimum(np.abs(e-med),25),axis=0); h=(np.abs(e-2.3)<2).sum(0)
        for j,b in enumerate(O):
            if b>a+4 and -.5<med[j]<9: B.append((round(float(mx[j]),2),int(h[j]),round(float(med[j]),1),fm(a),fm(b)))
    return sorted(B)[:top],sorted(B,key=lambda r:-r[1])[:top]
M_=S_1['M両方']; me=[leg('M','EUR/USD','sell')]; mc=S_1['M CHF']
for z,I,O in(('NY',range(90,330,5),range(300,600,5)),('LDN',range(390,630,5),range(600,900,5)),('JST',range(900,1080,5),range(1080,1320,5))):
    for n,l in(('EUR',me),('CHF',mc),('both',M_)): r=fit(l,z,list(I),list(O)); print('M',n,z,*r[0][:3],'null',[fit(l,z,list(I),list(O),s)[0][0][0] for s in range(1,9)])

V=px(UJ,leg('A3',UJ,'buy')[2],'JST',np.array([570,595]))
l=leg('A3',UJ,'buy'); l4=leg('A4',UJ,'buy')
for l in(l,l4):
    V=px(UJ,l[2],'JST',np.array([570,595])); print([(S_(d),round(float(b-a),1),round(float(q),1)) for d,(a,b),q in zip(l[2],V,l[3])])
for a in ((180,420),(180,380),(190,420)):
    for l in(me[0],mc[0]): V=px(l[0],l[2],'NY',np.array(a)); print(a,l[0],[(S_(d)[3:8],round(float((b-c)*(1 if l[1]=='buy' else -1)),1),round(float(q),1)) for d,(c,b),q in zip(l[2],V,l[3])])
