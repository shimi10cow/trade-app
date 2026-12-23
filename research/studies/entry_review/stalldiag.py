exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/stall.py').read().split("STALL=")[0])
for w in ('03-10-27','04-02-19'):
    t0=[x[0] for x in EV if f(x[0]).startswith(w)][0]; a,b=t0-25*1440,t0+1440
    print('==',w,f(t0))
    for e in run(1,a,b,'B'): print('  ',f(e[0]),'抜けた →',f(e[1]),e[2])
    P=[r for r in P4 if a<=r[2]<=b]; print('   H4 の山谷:',' '.join(f"{'山' if r[1]>0 else '谷'}{f(r[2])[3:11]}:{r[3]:.4f}" for r in P))
