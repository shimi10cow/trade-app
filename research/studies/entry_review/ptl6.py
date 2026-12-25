exec(open('ptl5.py').read().split("G={tf")[0])
C=collections.Counter(); E=[]
for o in U:
    tf=o['tf']; J,h,l,c,A,L=BAR[tf]; v=side(o,J,h,l)
    if not any(a<=o['t2']<=b for _,a,b in WIN) or uview(o['t2'])!=v: continue
    st=DW[tf]['st']; PV=DW[tf]['piv']
    # trend run containing t1 or the latest trend start with side v before t2
    starts=[r for i,r in enumerate(st) if r[1]==v and (i==0 or st[i-1][1]!=v) and r[3]<=o['t2']]
    if not starts: C[(tf,'トレンドなし')]+=1; continue
    org=starts[-1][3]
    lows=[r for r in PV if r[1]==-v and org-L<=r[2]<=o['t2']+L]
    ix=[i for i,r in enumerate(lows) if abs(r[2]-o['t1'])<=L*1.01]
    if not ix:
        C[(tf,'起点がトレンド内の山谷ではない' if o['t1']>=org-L else '起点がトレンドの起点より前')]+=1
        E.append((tf,f(o['t1']),f(org))); continue
    k=ix[0]; n=len([r for r in lows if r[2]<o['t2']-L])
    C[(tf,'起点=トレンドの起点' if k==0 else f'起点={k}つ後の押し安値', '2点目の前の最後の押し' if k==n-1 else '')]+=1
for k in sorted(C): print(k,C[k])
print(E[:12])
