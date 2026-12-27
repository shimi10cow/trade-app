# only the points the user moved, added or deleted (untouched auto points are not answers). Either view may match.
import json, pandas as pd, sys, subprocess
SP='/tmp/claude-0/s/784052288241/scratchpad/long20/'; DB='/home/user/trade-app/research/studies/entry_review/db/'
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d %H:%M')
def load(f):
    out={}
    for ln in open(DB+f):
        ln=ln[ln.find('{'):]
        try: o=json.loads(ln)
        except Exception: continue
        out[o['id']]=o
    return out
objs=[]
for o in load('areas_20261226d.jsonl').values(): objs+=[x for x in (o.get('data') or {}).get('objs',[]) if isinstance(x,dict)]
# auto seeds the page showed: every check list the items came from
seeds={}
for f in ['chk_old.json','chk_e0.json','chk_620.json','../review/data/check_EURUSD.json']:
    try:
        for it in json.load(open(SP+f))['look']: seeds[it['id']]={(m['t'],round(m['p'],5),m['txt']) for m in it['marks']}
    except FileNotFoundError: pass
def tfof(k): return k.split('-')[2] if '-DWC-' in k else k.split('-')[1][2:]
TOL={'W1':10080,'D1':2*1440,'H4':480}
E=[]
for x in objs:
    k=x.get('chk') or ''
    if x.get('src')!='dw' or k not in seeds or not str(x.get('note','')).isdigit(): continue
    key=(x['t1'],round(x['p1'],5),x['note'])
    if x.get('no'): E.append((tfof(k),'del',x,k))
    elif key not in seeds[k]: E.append((tfof(k),'set',x,k))
MK={tf:json.load(open(SP+f'vwave_{tf}.json')) for tf in ('W1','D1','H4')}
V='-v' in sys.argv; res={}
for tf,kind,x,k in E:
    A=[m for m in MK[tf] if abs(m['t']-x['t1'])<=TOL[tf] and m['txt']==x['note']]
    ok=bool(A) if kind=='set' else not A
    r=res.setdefault((tf,kind),[0,0]); r[0]+=ok; r[1]+=1
    if V and not ok: print(tf,kind,k[7:],d(x['t1']),x['note'],'| 自動ここ:',[(m['txt'],'買' if m['vw']>0 else '売') for m in MK[tf] if abs(m['t']-x['t1'])<=TOL[tf]])
print({f'{a}-{b}':f'{v[0]}/{v[1]}' for (a,b),v in sorted(res.items())}, '計',sum(v[0] for v in res.values()),'/',sum(v[1] for v in res.values()))
