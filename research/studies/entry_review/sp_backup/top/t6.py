import sys,os,json; sys.path.insert(0,'/home/user/trade-app/research/studies/entry_review/wavecls'); sys.path.insert(0,'/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad')
import pbline as PL, pandas as pd, numpy as np, ans
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%m-%d %H:%M')
E=ans.entries(); SPD='/tmp/claude-0/s/784052288241/scratchpad'
WIN={('EURUSD','2005'):('2005-02-01','2005-06-01'),('EURUSD','2012'):('2012-03-01','2012-06-01'),('AUDJPY','2023'):('2023-10-01','2024-01-01'),('AUDJPY','2019'):('2019-03-01','2019-06-01')}
DD={}
for (S,Y),(a,b) in WIN.items():
    D=PL.load(S,a,b); T=D[0]; M=json.load(open(f'{SPD}/review/data/dow_{S}_M15.json'))['piv']
    lo,hi=T[0],T[-1]; H1={(p[2]//60,p[1]) for p in D[6]}
    Mx=[[p[0],p[1],p[2]//60*60,p[3],p[4]] for p in M if lo<=p[2]<=hi and (p[2]//60,p[1]) not in H1]
    DD[(S,Y)]=(D, D[:6]+(sorted(D[6]+Mx,key=lambda p:p[2]),))
import itertools
for mode in ('H1だけ',)+tuple(f'M15{sp}' for sp in (4,6)):
    ok=n=0; drawn_none=0; nn=0; bad=[]
    for S,te,v,val,i in E:
        Y=pd.Timestamp(te*60,unit='s').strftime('%Y'); D=DD[(S,Y)][0]; Mx=[p for p in DD[(S,Y)][1][6] if p not in D[6]]
        r=PL.line3(D,te,v) if mode=='H1だけ' else PL.line4(D,Mx,te,v,SPAN=int(mode[3:]),NEAR=24); g=(r[0],r[2]) if r else None
        if val is None:
            nn+=1; drawn_none+= g is not None
            if g: bad.append((i,'いらないのに',d(g[0]),d(g[1])))
        else:
            n+=1
            w=(val[0]//60*60,val[1]//60*60); hit= g is not None and w==(g[0]//60*60,g[1]//60*60); ok+=hit
            if not hit: bad.append((i,'欲しい',d(w[0]),d(w[1]),'出た',d(g[0]) if g else None,d(g[1]) if g else None))
    print(mode,'欲しい線が合う',ok,'/',n,'｜いらない所に引いた',drawn_none,'/',nn)
    for x in bad: print('   ',x)
