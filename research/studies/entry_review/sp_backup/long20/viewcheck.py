exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
# all DB/DT neck breaks in the windows (scan every H4 bar, back=4h)
print('■ H4 ダブルボトム／トップのネック抜け（合意の定義）とあなたの目線')
for name,a,b in WIN:
    ev=[]
    for k in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=HJ[k]
        for v in (1,-1):
            if dbl(v,t,240): ev.append((t,v))
    out={'切り替えた（3日以内に同じ向きへ）':0,'もう同じ目線':0,'無視（逆の目線のまま／様子見）':0}
    for t,v in ev:
        nxt=[e for e in EV if t<e[0]<=t+3*1440 and e[1]==v]; u=uview(t)
        if u==v: out['もう同じ目線']+=1
        elif nxt or [e for e in EV if t-1440<=e[0]<=t and e[1]==v]: out['切り替えた（3日以内に同じ向きへ）']+=1
        else: out['無視（逆の目線のまま／様子見）']+=1
    print(' ',name,len(ev),'回',out)
print('■ 目線の向きに 20 日で 2 日足ATR 以上動いた（加熱）時間のうち、様子見だった割合')
for name,a,b in WIN:
    n=s=0
    for t in range(a,b,1440):
        u=uview(t)
        if u in(1,-1) or u==0:
            p=[e for e in EV if e[0]<=t]; d=[e[1] for e in p if e[1]!=0]; dv=d[-1] if d else 0
            if not dv: continue
            h=env(dv,t)['heat']
            if h>=2: n+=1; s+=(u==0)
    print(' ',name,f'加熱 {n} 日、そのうち様子見 {s} 日')
print('■ 今の目線と逆向きのネック抜け：切り替えた vs 無視')
rows=[]
for name,a,b in WIN:
    for k in range(HJ.searchsorted(a),HJ.searchsorted(b)):
        t=HJ[k]
        for v in (1,-1):
            u=uview(t)
            if u is None or u==v or not dbl(v,t,240): continue
            sw=bool([e for e in EV if t-1440<=e[0]<=t+3*1440 and e[1]==v])
            tr4,w4,age4=h4waves(t); e=env(v,t)
            rows.append(dict(win=name,when=f(t),v=v,u=u,sw=sw,h4same=(tr4==v),h4waves=w4,heat_old=-e['heat'],d1same=(st('D1',t)[1]==v),d1waves=e['d1waves'],pos=e['pos52']))
X=pd.DataFrame(rows); pd.set_option('display.width',200)
print(X.groupby('sw')[['h4same','d1same','h4waves','heat_old','d1waves','pos']].mean().round(2)); print(X.groupby('sw').size())
print(X[X.sw].to_string(index=False))
print(pd.crosstab(X.u.map({0:'様子見中',1:'買い目線中',-1:'売り目線中'}),X.sw.map({True:'切り替えた',False:'無視'})))
