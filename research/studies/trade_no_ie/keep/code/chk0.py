from trig import *; import pickle
A=pickle.load(open('w25/lab.pkl','rb')); L_=dt.date(2026,12,10); mon0=lambda d:d.weekday()==0
R={'A':('JST',-55,590),'B':('JST',595,900),'C':('NY',60,420),'D':('LDN',600,960),'N2':('LDN',840,960),'E':('JST',1320,2040),'F':('LDN',900,960),'N':('LDN',900,960),'G1':('JST',480,660),'G2':('JST',1080,1320),'G3':('JST',600,720),'G4':('JST',1110,1260),'G5':('JST',510,750),'G6':('JST',480,780),'H':('JST',480,1740),'J':('NY',0,180),'K1':('NY',660,1380),'K2':('NY',60,420),'L':('JST',1020,1500),'S':('NY',600,900),'A2':('LDN',540,1260)}
def mdl(y,tz,a,b):
    o=np.full(len(y),np.nan); mae=o.copy(); g=np.arange(a,b+1,5)
    for p in y.pair.unique():
        k=(y.pair==p).values; v=px(p,y.date[k],tz,g); s=np.where(y.dir[k]=='buy',1,-1); x=s[:,None]*(v-v[:,[0]]); o[k]=x[:,-1]; mae[k]=np.nanmin(x,axis=1)
    return o,mae
