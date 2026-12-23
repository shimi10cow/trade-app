exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
def last_break(tf,v,t,back):
    """the latest break, within `back`, of a propulsion line that supported the view v (buy view: rising line)"""
    b=[r[7] for r in PT[tf] if r[7] and r[6]==v and t-back<r[7]<=t]; return (t-max(b))/1440 if b else None
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
print('■ 様子見の印：直前の目線を支えていた推進TL が割れていたか')
rows=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,tf) in enumerate(E):
        if v!=0 or k==0: continue
        pv=E[k-1][1]
        if pv==0: continue
        rows.append(dict(when=f(t),前=('買' if pv>0 else '売'),H4割れ日前=last_break('H4',pv,t,5*1440),H1割れ日前=last_break('H1',pv,t,2*1440)))
X=pd.DataFrame(rows); print(X.round(1).to_string(index=False))
print('■ 比べる元：目線がある日（様子見でない）に、同じ条件（H4 5 日以内 or H1 2 日以内に割れ）だった割合')
n=h=0
for name,a,b in WIN:
    for t in range(a,b,240):
        u=uview(t)
        if u in (1,-1):
            n+=1; h+=(last_break('H4',u,t,5*1440) is not None or last_break('H1',u,t,2*1440) is not None)
print(f'  {h}/{n} = {h/n*100:.0f}%')
