import sys; sys.argv=['x','last']
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/cand_v2.py').read().split("VF={")[0])
L=json.load(open(f'{SP}/review/data/check_EURUSD.json'))['look']
E=[]
for name,a,b in WIN:
    if name=='2010': E=episodes(lambda n,t:uview(t),name,a,b)
for x in L[:8]:
    e=[e for e in E if e['te']==x['t']][0]; v=e['v']; t=e['t0']
    P=[r for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-60*1440 and r[1]==v]
    j=HJ.searchsorted(t,'right')-1
    br=[(f(r[2])[:11],round(r[3],4),f(HJ[HJ.searchsorted(r[4])+int(np.argmax(v*(Hc[HJ.searchsorted(r[4]):j+1]-r[3])>0))])[:11]) for r in P if (v*(Hc[HJ.searchsorted(r[4]):j+1]-r[3])>0).any()]
    lv=[(k,round(p,4)) for p,k in levels(v,t)]
    i=MJ.searchsorted(t,'right')-1
    print(f(x['t']),'押しの始まり',f(t),'価格',round(Mc[i],4),'ATR4',round(e['a4'],4)); print('   使った線',lv); print('   抜けた H4 の山（谷）: 位置・価格・抜けた時',br[-4:])
