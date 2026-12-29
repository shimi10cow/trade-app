# 12/29 (user: 「514 のやつはなんとか救出しないといけない、どうやったら救えそうか」): the touches the old M15 entry (wide_c2) took but the new one (TRIGN, 0.5・今) timed out on.
# At the old entry bar, why the new rule did not enter. In: SP/to514.json. Out: results/why514.json + print.
import os,sys,json,collections
src=open('cand_v7.py').read(); cut=src.index('for name,a,b in WIN: E_+=episodes'); exec(src[:cut])
T=json.load(open('/tmp/claude-0/s/784052288241/scratchpad/to514.json')); OUT=[]
for c in T:
    v,t0,lv,a4=c['v'],c['t0'],c['lv'],c['a4']; i=int(MJ.searchsorted(c['te'])); a=max(0,MJ.searchsorted(t0-24*60)); i0=MJ.searchsorted(t0)
    X=(Ml if v>0 else Mh); mg=float(os.environ.get('TMG','0'))*a4; at=lambda x: -1.0*a4<=v*(x-lv)<=TOUCHTOL*a4
    P=zigzag(a,i,ZZ*a4); seg=X[a:i]; li=a+int(seg.argmin() if v>0 else seg.argmax()); lo=float(X[li]); H=[p for p in P if p[0]==v and p[1]<li]
    d=dict(lo_line=round(float(v*(lo-lv)/a4),2), lo_before_touch=bool(li<i0-3))
    if not at(lo): r='底が線から 1 ATR4 超え向こう（触れる前の古い安値）' if li<i0-3 else '底が線から 1 ATR4 超え向こう'
    elif not H: r='底の前に確定した高値がない'
    else:
        L=H[-1][2]; d['pr']=round(float(v*(L-lo)/a4),2)
        if v*(L-lo)<PROM*a4: r='出入口が底から 0.5 ATR4 未満（小さい）'
        elif (v*(Mc[li+1:i]-L)>mg).any(): r='出入口はもう前に終値で抜けていた'
        elif not v*(Mc[i]-L)>mg: r='出入口がまだ抜けていない（古い入りの方が低い所で入った）'; d['left']=round(float(v*(L-Mc[i])/a4),2)
        else: r='この足なら入れた（前の触れを待っていた等）'
    OUT.append(dict(c,why=r,**d))
json.dump(OUT,open('results/why514.json','w'),ensure_ascii=False)
G=collections.defaultdict(list)
for o in OUT: G[o['why']].append(o)
for k,g in sorted(G.items(),key=lambda x:-len(x[1])): print(len(g), f"{round(100*sum(x['mfe']>=2 for x in g)/len(g))}%", k)
