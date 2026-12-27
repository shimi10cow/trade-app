import os, json, datetime
for kv in open('/home/user/trade-app/research/studies/entry_review/STD_ENV.sh').read().split('export ')[1].split('#')[0].split():
    k, v = kv.split('='); os.environ[k] = v
os.environ.update(BRF='0', H1S='0', FX='2', M15TL='0')
exec(open('mkfull.py').read().split("K=json.load(open('std.json'))")[0])
ER='/home/user/trade-app/research/studies/entry_review'
yr=lambda t: datetime.datetime.fromtimestamp(t*60, datetime.UTC).year
B={(e['te'],e['v']):e for e in json.load(open(f'{ER}/results/wide_cd5r3/wide.json'))}
R=[]
for d in json.load(open('e1_drop.json')):
    e=B[(d['te'],d['v'])]; v=e['v']; a4=e['a4']
    i0=MJ.searchsorted(d['first_t0']-4*60); i1=MJ.searchsorted(d['first_te'],'right')-1; i2=MJ.searchsorted(d['te'],'right')-1
    x=(Ml if v>0 else -Mh); lo1=x[i0:i1+1].min(); lo2=x[i1+1:i2+1].min() if i2>i1 else lo1
    newlow=lo2<lo1-0.05*a4/1   # price made a new pullback low (buy) after the first turn
    dist=v*(Mc[i2]-Mc[i1])/a4
    R.append(dict(e=e,newlow=bool(newlow),dist=float(dist),h=(d['te']-d['first_te'])/60, **d))
def g(Z):
    if not Z: return '0'
    E=[r for r in Z if yr(r['te'])%2==0]; O=[r for r in Z if yr(r['te'])%2==1]; f=lambda Y: f"{sum(r['e']['mfe']>=2 for r in Y)/len(Y):.0%}" if Y else '-'
    return f"{len(Z)} 件 2R {f(Z)}（偶 {f(E)}・奇 {f(O)}）"
print('最初の転換の後、押しの安値を更新（新しい押し）', g([r for r in R if r['newlow']]))
C=[r for r in R if not r['newlow']]
print('更新していない（同じ押しの追撃）', g(C))
for a,b in ((-9,0),(0,0.5),(0.5,1),(1,9)): print(f'  最初の転換より {a}〜{b} ATR4 先で入る', g([r for r in C if a<=r['dist']<b]))
json.dump([dict(te=r['te'],v=r['v'],newlow=r['newlow'],dist=r['dist'],h=r['h'],first_te=r['first_te'],first_t0=r['first_t0'],t0=r['t0']) for r in R],open('e1_drop2.json','w'))
