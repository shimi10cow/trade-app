"""Why do your trend lines have no auto match? Features of the misses."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tlval.py').read().split("# near misses")[0].replace("print(","(lambda *a,**k:None)("))
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json')) for tf in ('D1','H4','H1','M15')}
B={'D1':1440,'H4':240,'H1':60,'M15':15}
def piv_tf(t,p,kind,T):
    for tf in ('D1','H4','H1','M15'):
        for r in DW[tf]['piv']:
            if r[1]==kind and r[4]<=T and abs(r[3]-p)<=0.0003 and r[2]-B[tf]<=t<=r[2]+2*B[tf]: return tf
    return None
def trend(tf,T):
    st=DW[tf]['st']; k=[r for r in st if r[0]<=T]; return k[-1][1] if k else 0
C=collections.Counter(); rows=[]
for o,b in miss:
    T=o['rt']; j=X.index[J.searchsorted(T,'right')-1]; close=float(X.c.loc[j])
    up=o['p2']>o['p1']; lv=val(o['t1'],o['p1'],o['t2'],o['p2'],T); sup=close>lv
    kind=-1 if sup else 1
    pa,pb=piv_tf(o['t1'],o['p1'],kind,T),piv_tf(o['t2'],o['p2'],kind,T)
    tr=trend('H4',T); role=('推進' if (sup and tr>0) or (not sup and tr<0) else '調整') if tr else '?'
    gap=(o['t2']-o['t1'])/1440
    right=(T-o['t2'])/1440
    k=(role, '2点ともダウの山谷' if pa and pb else ('1点だけ' if pa or pb else 'どちらも山谷でない'))
    C[k]+=1; rows.append((o.get('tf'),role,pa,pb,round(gap,1),round(right,1),round(b[0],1) if b else None))
for k,v in sorted(C.items()): print(k,v)
g=np.array([r[4] for r in rows]); rt=np.array([r[5] for r in rows])
print('2点の間（日） 中央値',np.median(g),'／ 2点目から引いた時まで（日） 中央値',np.median(rt),' 2点目が引いた時の 1 日以内',(rt<=1).sum())
for r in rows[:25]: print(r)
