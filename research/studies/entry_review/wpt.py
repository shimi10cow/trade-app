exec(open('nk.py').read().split("rows=[]")[0])
K=json.load(open('h_e4f266.json'))
for x in sorted(L,key=lambda x:x['te']):
    if x['label'] is None: continue
    c=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240]
    if not c: continue
    e=c[0]; v,t=e['v'],e['t0']
    n1=npull(v,t); _WPT_ON[0]=True; n2=npull(v,t); w=wstart(v,t); _WPT_ON[0]=False
    print(x['label'],f(x['te']),'押し(ダウ)',n1,'押し(TL)',n2,'波の始まり',f(w))
