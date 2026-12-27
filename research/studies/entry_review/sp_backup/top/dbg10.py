import os
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ=os.environ.get('ZZ','0.5'))
src=open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0]
exec(src)
import datetime,calendar
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
T=lambda s:int(calendar.timegm(datetime.datetime.strptime(s,'%Y-%m-%d %H:%M').timetuple())//60)
for ts,v,te in [x.split('|') for x in os.environ['C'].split(',')]:
    v=int(v); t=T(ts); a4=A4[HJ.searchsorted(t,'right')-1]; tee=T(te)
    hi,lo=(Mh,Ml) if v<0 else (Ml,Mh); sg=-v; i0=MJ.searchsorted(t,'right'); s0=i0-4; zz=ZZ*a4
    lvl=[p for p,k in levels(v,t)]; r=trig5(v,t,t+2*1440,lvl[0] if lvl else 0,a4)
    print(ts,'答えの入る',te,'→ trig5',r and (f(r[0]),r[1]))
    i=MJ.searchsorted(tee,'right')-1
    seg=sg*hi[s0:i]; j=s0+int(seg.argmax())
    mn=None; m=None; k=j
    while k>=max(0,j-48):
        x=lo[k]
        if mn is None or sg*(x-mn)<0: mn,m=x,k
        elif sg*(hi[k]-mn)>zz: break
        k-=1
    print('   底/天井',f(int(MJ[j])),hi[j],'L',mn,f(int(MJ[m])),'rise/ATR',round(sg*(hi[j]-mn)/a4,2),'先に抜けた',[f(int(MJ[q])) for q in range(m+1,i) if sg*(Mc[q]-mn)<0][:3],'今',round(sg*(Mc[i]-mn)/a4,2))
