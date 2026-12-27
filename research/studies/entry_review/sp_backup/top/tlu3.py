exec(open('tlu.py').read().split("R=[]")[0])
R=json.load(open('tlu.json'))
print('piv sample',DW['H4']['piv'][:2])
c=collections.Counter(); pos=collections.Counter(); ex=[]
for o,v,same in R:
    tf=o['tf']; L=BAR[tf][5]; PV=DW[tf]['piv']
    lows=[r for r in PV if r[1]==-v]           # buy line connects lows: piv side -1 = low? check below
    def near(t): return min((abs(r[2]-t) for r in PV), default=1e9)<=L*1.01
    c[(tf,'起点がダウの点' if near(o['t1']) else '起点は点ではない','2点目がダウの点' if near(o['t2']) else '2点目は点ではない')]+=1
    ub=brk(tf,o['t1'],o['p1'],o['t2'],o['p2'],v)
    if ub is None: continue
    # same-side pivots between t1 and ub (price side: support line touches lows)
    sp=[r for r in PV if o['t1']+L<r[2]<ub and (v*(r[3]-(o['p1']+(o['p2']-o['p1'])*(r[2]-o['t1'])/(o['t2']-o['t1']))))<=1.0*BAR[tf][4][BAR[tf][0].searchsorted(r[2])] ]
    ts=[r[2] for r in sp]
    if not ts: pos[(tf,'間に点なし')]+=1; continue
    k=min(range(len(ts)),key=lambda i:abs(ts[i]-o['t2']))
    if abs(ts[k]-o['t2'])>L*1.01: pos[(tf,'2点目は点でない')]+=1; continue
    pos[(tf,'最初' if k==0 else ('最後（割れる前の最後の点）' if k==len(ts)-1 else '途中'),len(ts))]+=1
print(c); 
for k in sorted(pos): print(k,pos[k])
