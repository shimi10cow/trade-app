# user's final points (every answered item; newer DWC items win over older -b ones on the same timeframe and period) vs the auto count
import json, pandas as pd, sys
SP='/tmp/claude-0/s/784052288241/scratchpad/long20/'; DB='/home/user/trade-app/research/studies/entry_review/db/'
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d %H:%M')
MK={'W1':json.load(open(SP+'dwave_W1.json'))['marks'],'D1':json.load(open(SP+'dwave.json'))['marks'],'H4':json.load(open(SP+'dwave_H4.json'))['marks']}
def load(f):
    out={}
    for ln in open(DB+f):
        ln=ln[ln.find('{'):]
        try: o=json.loads(ln)
        except Exception: continue
        out[o['id']]=o
    return out
W=load('whynot_20261226d.jsonl'); objs=[]
for o in load('areas_20261226d.jsonl').values(): objs+=[x for x in (o.get('data') or {}).get('objs',[]) if isinstance(x,dict)]
ans=[k for k in W if '-DW' in k and (k.endswith('-b') or '-DWC-' in k)]
def tfof(k): return k.split('-')[2] if '-DWC-' in k else k.split('-')[1][2:]
TOL={'W1':10080,'D1':2*1440,'H4':480}
G={}
for k in ans:
    U=[x for x in objs if x.get('chk')==k and x.get('src')=='dw' and not x.get('no') and str(x.get('note','')).isdigit()]
    if U: G[k]=(tfof(k),min(x['t1'] for x in U),max(x['t1'] for x in U),U)
keep=[k for k in G if '-DWC-' in k or not any('-DWC-' in j and G[j][0]==G[k][0] and G[j][1]<G[k][2] and G[k][1]<G[j][2] for j in G)]
A_=[x for x in sys.argv[1:] if not x.startswith('-')]; ONLY=A_[0] if A_ else ''; V='-v' in sys.argv
tot=ok=0; per={}
for k in sorted(keep):
    tf,a,b,U=G[k]
    if ONLY and ONLY!=tf: continue
    A=[m for m in MK[tf] if a-TOL[tf]<=m['t']<=b+TOL[tf] and m['txt'].isdigit()]
    hit=lambda x: any(abs(m['t']-x['t1'])<=TOL[tf] and m['txt']==x['note'] for m in A)
    n=sum(hit(x) for x in U); tot+=len(U); ok+=n; p=per.setdefault(tf,[0,0]); p[0]+=n; p[1]+=len(U)
    if V: print(k[7:], f'{n}/{len(U)}', 'あなた:',' '.join(f"{d(x['t1'])[5:]}={x['note']}" for x in sorted(U,key=lambda x:x['t1']) if not hit(x)), '| 自動:',' '.join(f"{d(m['t'])[5:]}={m['txt']}" for m in A if not any(abs(m['t']-x['t1'])<=TOL[tf] and m['txt']==x['note'] for x in U)))
print('一致', ok, '/', tot, {k: f'{v[0]}/{v[1]}' for k, v in per.items()})
