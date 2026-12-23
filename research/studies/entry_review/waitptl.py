import sys
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/viewline.py').read().split("rows=[]")[0])
PT=json.load(open(sys.argv[1]))
def uview(t):
    p=[e for e in EV if e[0]<=t]; return p[-1][1] if p else None
def hit(v,t,back=5*1440): return any(r[7] and r[6]==v and t-back<r[7]<=t for r in PT['H4'])
waits=[]
for name,a,b in WIN:
    E=[e for e in EV if a<=e[0]<=b]
    for k,(t,v,_) in enumerate(E):
        if v==0 and k and E[k-1][1]!=0: waits.append((t,E[k-1][1]))
ordinary=[(t,uview(t)) for name,a,b in WIN for t in range(a,b,240) if uview(t) in(1,-1)]
print(sys.argv[1].split('/')[-1],'様子見の前 5 日に H4 推進TL 割れ',sum(hit(v,t) for t,v in waits),'/',len(waits),'｜ 普通の時間',f"{np.mean([hit(v,t) for t,v in ordinary])*100:.0f}%")
