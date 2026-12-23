exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/waitwhy.py').read().split("W=pd.DataFrame(rows)")[0])
UL=[u for u in O if u['type']=='t' and u.get('tf') in('H4','H1')]
def user_line_broken(v,t,back=5*1440):
    out=[]
    for u in UL:
        (t1,p1),(t2,p2)=sorted([(u['t1'],u['p1']),(u['t2'],u['p2'])]); side=1 if p2>p1 else -1
        if side!=v or t2>t: continue
        J,o,c=(HJ,None,Hc) if u['tf']=='H4' else (None,None,None)
        X=bars('4h' if u['tf']=='H4' else '1h',240 if u['tf']=='H4' else 60) if u['tf']=='H1' else None
        Jx,hx,lx,cx=(HJ,Hh,Hl,Hc) if u['tf']=='H4' else (X[0],X[1],X[2],X[3])
        i0,i1=Jx.searchsorted(max(t2,t-back)),Jx.searchsorted(t,'right')
        lv=p1+(p2-p1)/(t2-t1)*(Jx[i0:i1]-t1)
        if (v*(cx[i0:i1]-lv)<-0.1*a4(t)).any(): out.append(u['tf'])
    return ','.join(sorted(set(out)))
def h1flip(v,t,back):
    T=SK['H1']; S=DW['H1']['st']; return any(t-back<S[k][0]<=t and S[k][1]==-v for k in range(T.searchsorted(t-back),T.searchsorted(t,'right')))
def h4flip_later(v,t,fwd=10*1440):
    T=SK['H4']; S=DW['H4']['st']
    for k in range(T.searchsorted(t,'right'),T.searchsorted(t+fwd)):
        if S[k][1]==-v: return round((S[k][0]-t)/1440,1)
    return None
for r,(name,a,b) in [(None,w) for w in WIN]: pass
out=[]
for row in rows:
    t=[e[0] for e in EV if f(e[0])==row['when']][0]; pv=1 if row['前']=='買' else -1
    out.append(dict(row,ダブル逆5日=dbl(-pv,t,5*1440),あなたの線割れ5日=user_line_broken(pv,t),H1ダウ転換2日=h1flip(pv,t,2*1440),自動H4転換まで日=h4flip_later(pv,t)))
W=pd.DataFrame(out)
print(W[['when','前','H4ダウ転換3日','H4推進TL割れ5日','ダブル逆5日','あなたの線割れ5日','H1ダウ転換2日','自動H4転換まで日','加熱']].to_string(index=False))
