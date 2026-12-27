exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/flowuser.py').read().split("print('あなたの H4")[0])
import datetime
for w in ('03-10-13','10-03-04','18-04-20','04-02-19'):
    e=[x for x in sw if f(x).startswith(w)][0]; u=uview(e-60)
    print('==',f(e),'目線',u,'日足の形',state(u,e,0.10),'効率',round(eff(e),2))
    for o in TL:
        sl=(o['p2']-o['p1'])/(o['t2']-o['t1'])
        if not(o['t1']<e+5*1440 and o['t2']>e-60*1440): continue
        # first bar with close beyond, and consecutive count, around e
        j0,j1=HJ.searchsorted(e-10*1440),HJ.searchsorted(e+3*1440)
        be=[i for i in range(j0,j1) if u*(Hc[i]-(o['p1']+sl*(HJ[i]-240-o['t1'])))<0]
        print(f"  線 {f(o['t1'])[:8]}→{f(o['t2'])[:8]} 引いた時 {f(o.get('rt',0))} 傾き{'上' if sl>0 else '下'} 期間内で向こうの終値 {len(be)} 本 最初 {f(HJ[be[0]]) if be else '-'}")
