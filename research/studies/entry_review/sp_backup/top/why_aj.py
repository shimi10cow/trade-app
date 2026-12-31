import os, sys
os.chdir('/tmp/claude-0/s/784052288241/scratchpad')
os.environ['SYM']='AUDJPY'
WIDE=[l for l in open('/home/user/trade-app/research/studies/entry_review/wavecls/runwide.sh') if l.startswith('WIDE=')][0].split('"')[1].replace(' $WEXTRA','')
for kv in (WIDE+' M15TL=0 TOUCHH=24 DOORDAYS=10 PHDAYS=10 DBN=3 DBSHAPE=1 TRIGN=1 REARM=1 LINESW=1 BOTRESET=1 NOBLOCK=1').split():
    k,v=kv.split('='); os.environ[k]=v
src=open('long20/cand_v7.py').read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import pandas as pd
f=lambda t: pd.Timestamp(int(t)*60,unit='s').strftime('%m-%d %H:%M')
t=18737400; v=-1
print('H4 Dow pivots (low for sell=r[1]==-1):',[(f(r[2]),r[1],round(r[3],3)) for r in P4[:PK['H4'].searchsorted(t,'right')] if r[2]>=t-12*1440])
k=T4.searchsorted(t,'right')-1; print('H4 dow state now', S4[k][:2], f(S4[k][0]))
for kk in range(max(0,k-4),k+1): print('  S4',f(S4[kk][0]),S4[kk][1])
print('hz_new', hz_new(v,t)); print('door', door(v,t)); print('base', base(v,t))
