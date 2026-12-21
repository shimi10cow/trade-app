import sys,json,numpy as np,pandas as pd
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_hull.py').read().split('res={}')[0])
exec(open('/tmp/claude-0/-home-user-trade-app/13978ff6-6519-5f05-b953-f01dd0dd89a9/scratchpad/long20/ptl_hull.py').read().split("print('\\n--- 割れた線は")[1].split('out={}')[0].split('\n',1)[1])
for big,tf,span,gap,step in (('H4','H4',45,2,240),('H1','H1',8,0.5,60)):
    S=[(l,s,te) for l,s,te in U if (l['tf'] in('H4','D1'))==(big=='H4')]; n=0; lag=[]
    for l,s,te in S:
        a2=max(l['t1'],l['t2']); tb=before_break(l,s,max(te,a2+30*1440 if big=='H4' else a2+5*1440),tf); hit=None
        for t in range(int(a2)+step,int(min(tb,max(te,a2)+step))+1,step):
            Ls=hull_lines(tf,s,t,span*1440,gap*1440)
            if Ls and ok(l,Ls[-1],t): hit=t; break
        if hit: n+=1; lag.append((te-hit)/1440)
    print(f"{big}: あなたの線が自動の「一番新しい区間」として出ていた {n}/{len(S)}  （あなたが引いたのは、自動に出た時から平均 {np.mean(lag):.1f} 日後）")
