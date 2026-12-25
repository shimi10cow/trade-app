"""12/25: your trend lines (page objs, H4 / H1 't') vs the auto propulsion TLs: same origin? second point? break time?"""
import os,json,datetime,collections
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5',STGN='1')
exec(open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
H1J_,H1h,H1l,H1c_,A1=bars('1h',60)
BAR={'H4':(HJ,Hh,Hl,Hc,A4,240),'H1':(H1J_,H1h,H1l,H1c_,A1,60)}
O=json.load(open('db10/all.json'))['objs']
seen=set(); U=[]
for o in O:
    if o.get('type')!='t' or o.get('tf') not in BAR or not o.get('t2') or o.get('no'): continue
    k=(o['tf'],o['t1'],round(o['p1'],4),o['t2'],round(o['p2'],4))
    if k in seen: continue
    seen.add(k); U.append(o)
def side(o,J,h,l):   # +1 = line under price (support, connects lows), -1 = over price
    i1=J.searchsorted(o['t1']+1); i2=J.searchsorted(o['t2']+1)
    mid=(h[i1:i2+1]+l[i1:i2+1])/2; ln=o['p1']+(o['p2']-o['p1'])*((J[i1:i2+1]-BAR[o['tf']][5])-o['t1'])/(o['t2']-o['t1'])
    return 1 if (mid>ln).mean()>0.5 else -1
def brk(tf,t1,p1,t2,p2,v,tol=0.0,n=1,frm=None):
    J,h,l,c,A,L=BAR[tf]; i=J.searchsorted((frm or t2)+L)
    run=0
    for k in range(i,min(len(J),i+600)):
        ln=p1+(p2-p1)*((J[k]-L)-t1)/(t2-t1)
        if v*(c[k]-ln)< -tol*A[k]: run+=1
        else: run=0
        if run>=n: return int(J[k])
    return None
R=[]
for o in U:
    tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    # auto propulsion TLs on this TF with the same origin (within 2 bars) and side
    same=[r for r in PT[tf] if r[6]==v and abs(r[2]-o['t1'])<=2*L]
    R.append((o,v,same))
c=collections.Counter()
for o,v,same in R:
    c[(o['tf'],'起点が同じ自動の線あり' if same else '起点が同じ線なし')]+=1
print(c)
json.dump([[o,v,[list(map(float,r[:6]))+[r[6],r[7]] for r in same]] for o,v,same in R],open('tlu.json','w'))
