"""Where are your trend line points? Distance to the nearest wick extreme of your line's TF (swing of K bars each side) and to the Dow pivots."""
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tlval.py').read().split("O=[o for o")[0])
O=[o for o in json.load(open(f'{SP}/db10/all.json'))['objs'] if o['type']=='t' and not o.get('del') and o.get('rt') and o.get('t2') and not o.get('src')]
FR={}
for tf,rule,b in (('M15','15min',15),('H1','1h',60),('H4','4h',240),('D1','1D',1440)):
    Y=m.resample(rule).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
    if tf=='D1': Y=Y[Y.index.dayofweek<5]
    JJ=np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index))); pc=Y.c.shift(); A=pd.concat([Y.h-Y.l,(Y.h-pc).abs(),(Y.l-pc).abs()],axis=1).max(axis=1).ewm(alpha=1/14).mean().values
    FR[tf]=(JJ,Y.o.values,Y.h.values,Y.l.values,Y.c.values,A,b)
DW={tf:json.load(open(f'{SP}/review/data/dow_EURUSD_{tf}.json'))['piv'] for tf in FR}
C=collections.Counter(); W=collections.Counter(); DP=collections.Counter()
for o in O:
    tf=o.get('tf') or 'H4'; JJ,Op,H,L,Cl,A,b=FR[tf]; T=o['rt']
    i1=JJ.searchsorted(T,'right')-1; lv=val(o['t1'],o['p1'],o['t2'],o['p2'],T); sup=Cl[i1]>lv
    for t,p in ((o['t1'],o['p1']),(o['t2'],o['p2'])):
        i=JJ.searchsorted(t,'right')-1; a=A[i]
        ext=(L if sup else H); w=slice(max(0,i-3),i+4); j=max(0,i-3)+int(np.argmin(ext[w]) if sup else np.argmax(ext[w]))
        d=abs(p-ext[j])/a; body=min(Op[i],Cl[i]) if sup else max(Op[i],Cl[i])
        C['ヒゲ先 0.15ATR 以内' if d<=0.15 else ('0.4ATR 以内' if d<=0.4 else '離れている')]+=1
        W['実体の端に近い' if abs(p-body)/a<abs(p-ext[i])/a else 'ヒゲ先に近い']+=1
        k=-1 if sup else 1; tfs=[q for q in ('D1','H4','H1','M15') if any(r[1]==k and abs(r[3]-p)<=0.15*a and abs(r[2]-t)<=2*FR[q][6] for r in DW[q] if abs(r[2]-t)<=2*FR[q][6])]
        DP[tfs[0] if tfs else 'なし']+=1
print('あなたの線の点（',2*len(O),'個）：',dict(C)); print('ヒゲ先か実体か：',dict(W)); print('近くにあるダウの山谷の一番上の時間足：',dict(DP))
