exec(open('c12.py').read().split("C=json.load")[0].replace("exec(open('mkcon.py')","exec(open('mkcon.py')"))
_S1=DW['H1']['st']
def h1tr(t): k=SK['H1'].searchsorted(t,'right')-1; return _S1[k][1] if k>=0 else 0
SD=DW['D1']['st']
def d1tr(t): k=SK['D1'].searchsorted(t,'right')-1; return SD[k][1] if k>=0 else 0
def lastbrk(v,t,tf): b=[r[7] for r in PT[tf] if r[6]==-v and r[7] and r[7]<=t]; return round((t-max(b))/1440,1) if b else None
K=json.load(open('r_2863d.json'))
LL=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
for x in sorted(LL,key=lambda x:x['te']):
    if x['label'] is None: continue
    c=[e for e in K if e['v']==x['v'] and abs(e['te']-x['te'])<=240]
    if not c: continue
    e=c[0]; v,t=e['v'],e['t0']
    if h4tr(t)==v: continue
    print(x['label'],f(x['te']),'買' if v>0 else '売','H1',h1tr(t),'D1',d1tr(t),'逆H4TL割れ(日前)',lastbrk(v,t,'H4'),'逆D1TL割れ',lastbrk(v,t,'D1'),'H4逆の押し',npull(-v,t),'H4逆の進み',round(_run4(-v,t),1),e['line'])
