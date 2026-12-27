exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/tlval4.py').read().split("C=collections.Counter()")[0])
for o in [x for x in O if x.get('tf')=='H4'][:4]:
    JJ,Op,H,L,Cl,A,b=FR['H4']
    for t,p in ((o['t1'],o['p1']),(o['t2'],o['p2'])):
        i=JJ.searchsorted(t,'right')-1
        print(f(t),round(p,5),'足',f(JJ[i]),'H',H[i],'L',L[i],'| 前後の安値',[round(x,5) for x in L[i-2:i+3]],'高値',[round(x,5) for x in H[i-2:i+3]])
    print('rt',f(o['rt']),o.get('lock'),o.get('note'))
o=[x for x in O if x.get('tf')=='H4'][0]; JJ,Op,H,L,Cl,A,b=FR['H4']
a=JJ.searchsorted(o['t1'],'right')-1; bb=JJ.searchsorted(o['t2'],'right')-1; i1=JJ.searchsorted(o['rt'],'right')-1
v=lambda i:o['p1']+(o['p2']-o['p1'])*(i-a)/max(1,bb-a)
print(a,bb,i1,Cl[i1],v(i1),[ (round(L[i],5),round(v(i),5)) for i in (a,bb)])
