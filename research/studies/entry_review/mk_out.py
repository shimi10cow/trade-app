import os,json,datetime
exec(open('long20/cand_v7.py').read().split("for name,a,b in WIN: E_+=episodes(_vf,name,a,b)")[0])
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
SL=[o for o in json.load(open('db10/all.json'))['objs'] if o.get('type')=='sl']
def out(v,te,BUF=0.1,DAYS=30):
    ie=MJ.searchsorted(te,'right')-1; a4=A4[HJ.searchsorted(te,'right')-1]; px=float(Mc[ie])
    P=zigzag(max(0,ie-96),ie+1,ZZ*a4); lw=[p for p in P if p[0]==-v]
    if not lw: return None
    ex=lw[-1][2]
    seg=(Ml if v>0 else Mh)[lw[-1][1]:ie+1]; ex=float(seg.min() if v>0 else seg.max())   # the turn's bottom (not broken since)
    sl=ex-v*BUF*a4; R=v*(px-sl)
    if R<=0: return None
    end=MJ.searchsorted(te+DAYS*1440,'right'); mfe=0.0
    for i in range(ie+1,min(end,len(MJ))):
        if v*((Ml[i] if v>0 else Mh[i])-sl)<=0: break
        mfe=max(mfe,v*((Mh[i] if v>0 else Ml[i])-px)/R)
    return dict(te=te,v=v,R=R,Ra4=R/a4,mfe=mfe)
import statistics as st
L=[]
for o in M:
    v=1 if o['type']=='pb' else -1; r=out(v,int(o['t1']))
    if r: L.append(r)
print('印',len(M),'計算できた',len(L))
def row(name,L):
    m=[e['mfe'] for e in L]; r=lambda x:sum(1 for v in m if v>=x)/len(m)
    print(f"  {name:10s} {len(L):3d}件 損切り幅 中央 {st.median(e['Ra4'] for e in L):.2f}ATR4・{st.median(e['R'] for e in L)*1e4:.0f}pips | 1R {r(1):.0%} 2R {r(2):.0%} 3R {r(3):.0%} 5R {r(5):.0%} | 伸び 中央 {st.median(m):.1f}R")
row('全部',L)
for nm,a,b in WIN: row(nm,[e for e in L if a<=e['te']<b])
row('窓の外',[e for e in L if not any(a<=e['te']<b for _,a,b in WIN)])
row('買い',[e for e in L if e['v']>0]); row('売り',[e for e in L if e['v']<0])
json.dump(L,open('marks_out.json','w'))
print('自分の損切り線 sl の数',len(SL))
