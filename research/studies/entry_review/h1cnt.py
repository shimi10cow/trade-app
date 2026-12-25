import os,json
os.environ.update(BR='1',HZ='2',R2='1',R4='1',FX='3',STG='2',DBP='0.3',TORI='2',TMG='0.1',NEWEP='1',DOORTOL='0.3',TRIG='7',ZZ='0.5')
src=open('long20/cand_v7.py').read().split("E_=[]; USED.clear()")[0]
exec(src)
import datetime
f=lambda t:datetime.datetime.fromtimestamp(t*60,datetime.UTC).strftime('%y-%m-%d %H:%M')
L=json.load(open('/home/user/trade-app/research/studies/entry_review/trendline_data/user/answer_labels_20261225.json'))
P1=DW['H1']['piv']; K1=PK['H1']
def h1up(v,t):
    t0=wstart(v,t); Q=[r for r in P1[:K1.searchsorted(t,'right')] if r[1]==v and r[2]>=t0]
    n=0; best=None
    for r in Q:
        if best is None or v*(r[3]-best)>0: n+=1; best=r[3]
    return n, round((t-t0)/1440,1), npull(v,t)
for x in L:
    if x['label'] is None: continue
    print(x['label'],f(x['te']),'H1 更新',*h1up(x['v'],x['te']-60))
