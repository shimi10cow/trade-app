"""What separates the candidates the user also took from the rest (user view). Narrowing ideas only, no R."""
import sys; sys.argv=['x','last']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0])
SH=DW['H1']['st']
def h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return SH[k][1]
E=[]
for name,a,b in WIN: E+=episodes(lambda n,t:uview(t),name,a,b)
E=[e for e in E if e['trig'] not in('失敗','時間切れ')]
R=[]
for e in E:
    v,t=e['v'],e['te']; a4=e['a4']
    took=any((1 if o['type']=='pb' else -1)==v and e['t0']-4*60<=o['t1']<=e['te']+8*60 for o in M)
    hp=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[1]==v]; H=hp[-1][3] if hp else None
    i0=MJ.searchsorted(e['t0']-4*60); i1=MJ.searchsorted(t,'right'); x=(Ml[i0:i1].min() if v>0 else Mh[i0:i1].max())
    depth=v*(H-x)/a4 if H else np.nan
    j=MJ.searchsorted(t,'right')-1; off=v*(Mc[j]-x)/a4
    R.append(dict(取った=took,線=e['line'],きっかけ=e['trig'],押しの深さ=depth,底から=off,H1同じ=h1tr(t)==v,H4同じ=h4tr(t)==v,D1同じ=None))
X=pd.DataFrame(R); print('候補',len(X),'取った',X.取った.sum())
for c in ('線','きっかけ','H1同じ','H4同じ'):
    print(X.groupby(c).取った.agg(['count','sum']).T.to_string()); print()
for c,bins in (('押しの深さ',[-9,0.5,1,1.5,2,3,99]),('底から',[-1,0.2,0.4,0.7,1.0,9])):
    print(c, X.groupby(pd.cut(X[c],bins),observed=True).取った.agg(['count','sum']).T.to_string()); print()
# ask list: 20 candidates the user did NOT take in 2010 (user view), spread over the year and over line / trigger kinds
X['t']=[e['te'] for e in E]; X['v']=[e['v'] for e in E]
N=X[(~X.取った)&(X.t>=21030000)&(X.t<=21440000)].sort_values('t')
keep=[];last=-1e9
seen={}
for _,r in N.iterrows():
    key=(r['線'],r['きっかけ'])
    if r.t-last>=6*1440 and seen.get(key,0)<4: keep.append(r); last=r.t; seen[key]=seen.get(key,0)+1
keep=keep[:20]
L=[]
for r in keep:
    q=(f"自動ではここで{'買い' if r.v>0 else '売り'}の候補（線：{r.線}、きっかけ：{r.きっかけ}、押しの深さ {r.押しの深さ:.1f}ATR4）。"
       "あなたは入っていない。入らない理由は？（線が違う・効いていない／きっかけが違う／目線が違う／形が悪い／その他）")
    L.append(dict(id=f"EURUSD-C{int(r.t)}",t=int(r.t),s=int(r.v),kind='自動の候補・取らなかった所',q=q,text=q,items=[[f"{r.線}／{r.きっかけ}",True]]))
P=f'{SP}/review/data/check_EURUSD.json'; J=json.load(open(P)); J['look']=L; json.dump(J,open(P,'w'),ensure_ascii=False)
print('ページの一覧',len(L))
