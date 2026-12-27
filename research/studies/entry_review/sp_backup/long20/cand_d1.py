"""前の高値 candidates (user view): does 'D1 still has room' separate the ones the user took?"""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2f.py').read().split("# ask list")[0])
D=open(f'{SP}/long20/deep3.py').read()
exec("def segs"+D.split("def segs")[1].split("def dwaves")[0]); exec("def zz"+D.split("def zz")[1].split("print('起点")[0])
S1=DW['D1']['st']; PD=DW['D1']['piv']
def origin(t,v,ml=10):
    G=[g for g in segs(ml) if g[0]<=t and g[1]==v]
    if not G: return None
    P=[r for r in PD[:PK['D1'].searchsorted(G[-1][0],'right')] if r[1]==-v]; return P[-1][2] if P else None
def eff(t,N=30):
    i=DJ.searchsorted(t,'right')-1; return abs(Dc[i]-Dc[i-N])/np.abs(np.diff(Dc[i-N:i+1])).sum()
def d1room(v,t):
    k=SK['D1'].searchsorted(t,'right')-1
    if S1[k][1]!=v: return '日足が逆'
    if eff(t)<=0.10: return '日足レンジ'
    o=origin(t,v); w=zz(t,v,o,2.0,0.38) if o else 1
    return '日足 1〜3 波' if w<=3 else '日足 4 波以降'
X['日足']=[d1room(e['v'],e['te']) for e in E]
P=X[X.線.str.contains('前の高値')]
print('前の高値の候補',len(P),'取った',P.取った.sum())
print(P.groupby('日足').取った.agg(['count','sum']).T.to_string())
print('\n全部の候補'); print(X.groupby('日足').取った.agg(['count','sum']).T.to_string())
print('\n前の高値に推進TL・砦が重なる',P.線.str.contains('・').sum(),'取った',P[P.線.str.contains('・')].取った.sum())
