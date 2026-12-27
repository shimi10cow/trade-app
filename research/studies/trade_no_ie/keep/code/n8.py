from n1 import *; import warnings; warnings.simplefilter('ignore')
def fit(legs,z,I,O,seed=0,top=4):
    q=np.concatenate([l[3] for l in legs]); q=np.random.default_rng(seed).permutation(q) if seed else q
    V=grid(legs,z,np.array(I)).astype(float); X=grid(legs,z,np.array(O)).astype(float); B=[]
    for i,a in enumerate(I):
        e=X-V[:,[i]]-q[:,None]; med=np.nanmedian(e,axis=0); mx=np.nanmean(np.minimum(np.abs(e-med),25),axis=0); h=(np.abs(e-2.3)<2).sum(0)
        for j,b in enumerate(O):
            if b>a+4 and -.5<med[j]<9: B.append((round(float(mx[j]),2),int(h[j]),round(float(med[j]),1),fm(a),fm(b)))
    return sorted(B)[:top],sorted(B,key=lambda r:-r[1])[:top]
a3,a4=leg('A3',UJ,'buy'),leg('A4',UJ,'buy'); I,O=list(range(420,600)),list(range(560,625))
for n,l in(('A3',[a3]),('A4',[a4]),('A3+A4',[a3,a4])):
    r=fit(l,'JST',I,O); print(n,len(np.concatenate([x[3] for x in l])),*r[0],'\n   by hit',*r[1]); print('   null err/hit',[(lambda f:(f[0][0][0],f[1][0][1]))(fit(l,'JST',I,O,s)) for s in range(1,13)])
# known A timing on same scale, for variants of exit; and Fridays that are gotobi
for (i,o) in((540,590),(550,590),(565,590),(570,600),(430,590),(-55,590),(510,595)):
    for n,l in(('A3',a3),('A4',a4)):
        V=px(UJ,l[2],'JST',np.array([i,o])); print(n,fm(i),fm(o),[(S_(d)[3:8],round(float(b-a)),round(float(q))) for d,(a,b),q in zip(l[2],V,l[3])])
M_=S_1['M両方']; me=[leg('M','EUR/USD','sell')]; mc=S_1['M CHF']
for z,I,O in(('NY',range(90,330,5),range(300,600,5)),('LDN',range(390,630,5),range(600,900,5)),('JST',range(900,1080,5),range(1080,1320,5))):
    for n,l in(('EUR',me),('CHF',mc),('both',M_)): r=fit(l,z,list(I),list(O)); print('M',n,z,*r[0][:3],'null',[fit(l,z,list(I),list(O),s)[0][0][0] for s in range(1,9)])
