import sys,json,datetime,numpy as np
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit.py').read().split('VAR=')[0])
O=json.load(open(sys.argv[1]))['objs']; V=sorted([o for o in O if o['type'] in('tu','td','tn')],key=lambda o:o['t1'])
g=lambda t:datetime.datetime.utcfromtimestamp(t*60).strftime('%m-%d')
X=F['H4']; J=X.J.values
for k,o in enumerate(V):
    a=o['t1']; b=V[k+1]['t1'] if k+1<len(V) else a+20*1440
    i,j=np.searchsorted(J,a),np.searchsorted(J,b); A=X.atr.values[i]; c0=X.c.values[i]
    up=(X.h.values[i:j].max()-c0)/A; dn=(c0-X.l.values[i:j].min())/A; net=(X.c.values[j-1]-c0)/A
    print(f"{ {'tu':'買い','td':'売り','tn':'様子見'}[o['type']]} {g(a)}〜{g(b)}: 上に最大 {up:.1f} / 下に最大 {dn:.1f} / 最後 {net:+.1f} (H4 ATR)")
