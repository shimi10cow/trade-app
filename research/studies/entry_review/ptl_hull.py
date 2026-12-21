"""Draft rule from the user's answers (CHART_READING 7-6..7-11): a line from the extreme of the move that keeps every candle on one side
(lower convex hull of the lows for a rising line); when the move steepens, the newer hull segment (point 2 -> 3)."""
import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_fit2.py').read().split('def auto2')[0])
def hull_lines(tf,s,te,span,gap,origin='min'):
    X=F[tf]; J=X.J.values; j=np.searchsorted(J,te,'right')-1       # last bar that has opened by te
    j-= 1                                                             # use closed bars only
    i0=np.searchsorted(J,te-span); y=(X.l.values if s>0 else -X.h.values)*s if False else (X.l.values if s>0 else X.h.values)
    v=s*y                                                             # rising-line view: lows (buy) / -highs (sell) -> minimise s*v... keep simple
    seg=np.arange(i0,j+1)
    if len(seg)<3: return []
    o=seg[np.argmin(s*y[seg])] if s>0 else seg[np.argmax(y[seg])]
    pts=[(J[k],y[k]) for k in range(o,j+1)]
    # lower hull (buy) / upper hull (sell) from the origin
    H=[]
    for p in pts:
        while len(H)>=2:
            (x1,y1),(x2,y2)=H[-2],H[-1]
            cross=(x2-x1)*(p[1]-y1)-(y2-y1)*(p[0]-x1)
            if (cross<=0 and s>0) or (cross>=0 and s<0): H.pop()
            else: break
        H.append(p)
    out=[]
    for (x1,y1),(x2,y2) in zip(H[:-1],H[1:]):
        if x2-x1<gap: continue
        out.append(dict(ta=x1,tb=x2,line=lambda t,x1=x1,y1=y1,x2=x2,y2=y2: y1+(y2-y1)/(x2-x1)*(t-x1),br=False))
    return out
res={}
for big,tf in (('H4','H4'),('H1','H1')):
    S=[(l,s,te) for l,s,te in U if (l['tf'] in('H4','D1'))==(big=='H4')]
    for span in ((15,30,45) if big=='H4' else (3,5,8)):
        for gap in ((1,2,3) if big=='H4' else (0.25,0.5,1)):
            for pick in ('first','last','best_of_all'):
                n=0
                for l,s,te in S:
                    Ls=hull_lines(tf,s,te,span*1440,gap*1440)
                    if not Ls: continue
                    if pick=='first': n+=ok(l,Ls[0],te)
                    elif pick=='last': n+=ok(l,Ls[-1],te)
                    else: n+=any(ok(l,x,te) for x in Ls)
                res[(big,span,gap,pick)]=(n,len(S))
for big in ('H4','H1'):
    r=sorted([(v[0],k) for k,v in res.items() if k[0]==big],reverse=True)[:6]
    print(big,'線',res[r[0][1]][1],'本'); [print('  一致',n,'| 期間',k[1],'日 間隔≥',k[2],'日',k[3]) for n,k in r]
print('\n--- 割れた線は「割れる直前」で比べる')
def before_break(l,s,te,tf):
    X=F[tf]; J=X.J.values; a1,a2=sorted([(l['t1'],l['p1']),(l['t2'],l['p2'])]); A=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    line=lambda t: a1[1]+(a2[1]-a1[1])/(a2[0]-a1[0])*(t-a1[0])
    ib=np.searchsorted(J,a2[0]); j=np.searchsorted(J,te,'right')-1
    for k in range(ib+1,j+1):
        o,c=X.o.values[k],X.c.values[k]
        if s*max(o,c) < s*line(J[k]) if s>0 else s*min(o,c) < s*line(J[k]): return int(J[k])     # whole body beyond the line
    return te
out={}
for big,tf in (('H4','H4'),('H1','H1')):
    S=[(l,s,te) for l,s,te in U if (l['tf'] in('H4','D1'))==(big=='H4')]
    for span in ((30,45) if big=='H4' else (3,5,8)):
        for gap in ((1,2) if big=='H4' else (0.25,0.5)):
            for pick in ('first','last','any'):
                n=0
                for l,s,te in S:
                    t2=before_break(l,s,te,tf); Ls=hull_lines(tf,s,t2,span*1440,gap*1440)
                    if not Ls: continue
                    n+= ok(l,Ls[0],t2) if pick=='first' else ok(l,Ls[-1],t2) if pick=='last' else any(ok(l,x,t2) for x in Ls)
                out[(big,span,gap,pick)]=(n,len(S))
for big in ('H4','H1'):
    for pick in ('first','last','any'):
        b=max([(v[0],k) for k,v in out.items() if k[0]==big and k[3]==pick]); print(big,pick,'一致',b[0],'/',out[b[1]][1],'| 期間',b[1][1],'日 間隔≥',b[1][2])
print('\n--- H4 の線ごと：自動の候補（1点目→2点目、2点目→3点目…）とあなたの線')
for l,s,te in sorted([x for x in U if x[0]['tf'] in('H4','D1')],key=lambda x:x[2]):
    t2=before_break(l,s,te,'H4'); Ls=hull_lines('H4',s,t2,45*1440,2*1440); u=sorted([l['t1'],l['t2']])
    A4=F['H4'].atr.values[F['H4'].J.searchsorted(te,'right')-1]
    c=' / '.join(f"{f(x['ta'])[3:8]}→{f(x['tb'])[3:8]}({abs(x['line'](x['tb'])-x['line'](x['ta']))/A4/max((x['tb']-x['ta'])/1440,0.1):.2f}){'◎' if ok(l,x,t2) else ''}" for x in Ls)
    print(f"{'買' if s>0 else '売'} {f(te)[:8]} あなた {f(u[0])[3:8]}→{f(u[1])[3:8]} | 候補 {c}")
