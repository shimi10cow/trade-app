exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep3.py').read().split("print('\\n(3)")[0].split("print('(1)")[0])
exec("def rng"+open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/deep3.py').read().split("def rng")[1].split("for name,a,b in WIN")[0])
print(len(DJ),DJ.searchsorted(17660000))
for N in (60,90):
  for name,a,b in WIN:
    s=''
    for t in range(a,b,14*1440):
        if DJ.searchsorted(t)<N+2: s+=f"{f(t)[3:8]}? "; continue
        nh,nl,d1,d2,w=rng(t,N)
        hiside=nh>=2 and (DJ.searchsorted(t)-1)-0>=0
        i=DJ.searchsorted(t,'right')-1; dh=i-(i-N+1+int(np.argmax(Dh[i-N+1:i+1]))); dl=i-(i-N+1+int(np.argmin(Dl[i-N+1:i+1])))
        lab='R' if (nh>=2 and dh>=10 and nl>=1) or (nl>=2 and dl>=10 and nh>=1) else '-'
        s+=f"{f(t)[3:8]}{lab} "
    print(N,name,s)
print('効率（N 日の正味の動き ÷ 道のり）と、N 日の幅 ÷ 日足ATR')
for N in (30,50):
  for name,a,b in WIN:
    s=''
    for t in range(a,b,14*1440):
        i=DJ.searchsorted(t,'right')-1
        if i<N+1: s+='? '; continue
        er=abs(Dc[i]-Dc[i-N])/np.abs(np.diff(Dc[i-N:i+1])).sum()
        s+=f"{f(t)[3:8]}:{er:.2f} "
    print(N,name,s)
