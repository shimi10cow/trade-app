import os,json
os.environ.update(BR='1',TRIG='6',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1')
exec(open('mkchk5.py').read().split("out=[]")[0])
import datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%m-%d %H:%M')
for e in [e for e in ent if 25220000<=e['t0']<25445000]:
    v,t0,te=e['v'],e['t0'],e['te']
    out=[]
    for tf,bk in (('H4',20*1440),('D1',60*1440)):
        for r in PT[tf]:
            if r[6]==-v and r[7] and te-bk<=r[7]<=te: out.append(f"{tf} {'上昇' if v<0 else '下降'}TL {f(r[2])}→{f(r[4])} 割れ{f(r[7])}")
    h1=[f"{f(r[2])}→{f(r[4])} 抜け{f(r[7]) if r[7] else 'まだ'}" for r in CT['H1'] if r[6]==v and r[0]<=te and r[2]>=t0-4*1440 and (r[1]>t0-240)]
    hz=[(k,round(p,5)) for p,k in levels(v,t0)][:6]
    print(f(t0),f(te),'買' if v>0 else '売',e['line'],'\n   逆TL割れ:',out,'\n   H1調整:',h1,'\n   水平:',hz)
