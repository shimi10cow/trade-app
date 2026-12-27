from mo import P,SG,Z,ds,tg,pd,np
import random
B={(z,d):pd.Timestamp(d).tz_localize(Z[z]).value for z in Z for d in ds}; mn=60*10**9
def score(z,m,tgt,H=960,tol=1.5):
    out={}
    ex=np.arange(10,H,5)
    for k,d in enumerate(ds):
        t=B[z,d]+m*mn; e=0
        for p in SG: e=np.maximum(e,np.abs(SG[p][0]*(P(p,t)-P(p,t+ex*mn))-SG[p][1]-tgt[p][k]))
        out[d]=[round((t+x*mn-B['JST',d])/3.6e12,2) for x in ex[e<tol]]
    return out
R=[]
for z,a,b in(('JST',540,1320),('LDN',60,840)):
    for m in range(a,b,5): s=score(z,m,tg); R.append((sum(bool(v) for v in s.values()),bool(s[ds[1]]),z,m/60))
R.sort(key=lambda r:(-r[0],-r[1])); print('共通の出口がある日数',R[:14])
# null: shuffle targets across days
rng=np.random.default_rng(0); b=[]
for _ in range(12):
    pr=rng.permutation(len(ds)); t2={p:tg[p][pr] for p in SG}; b.append(max(sum(bool(v) for v in score('LDN',m,t2).values()) for m in range(60,840,20)))
print('でたらめ時の最高(20分刻み)',b,'実データ同刻み',max(sum(bool(v) for v in score('LDN',m,tg).values()) for m in range(60,840,20)))
for z,m in(('LDN',480),('JST',960)):
    print(z,m/60); [print('  ',d,v) for d,v in score(z,m,tg).items()]
