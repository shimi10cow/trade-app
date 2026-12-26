# 12/26: one step — save the page DB snapshot to the repo, then print every item's comment and the points the user moved/added/deleted
# usage: python3 diffs.py <areas.txt> <whynot.txt> <tag> <check.json used for the seeds>
import json, sys, shutil, pandas as pd
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paths
DB=paths.DB+'/'
fa, fw, tag, chk = sys.argv[1:5]
shutil.copy(fa, DB+f'areas_{tag}.jsonl'); shutil.copy(fw, DB+f'whynot_{tag}.jsonl')
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d %H:%M')
def load(f):
    out={}
    for ln in open(f):
        ln=ln[ln.find('{'):]
        try: o=json.loads(ln)
        except Exception: continue
        out[o['id']]=o
    return out
w=load(fw); objs=[]
for o in load(fa).values(): objs+=[x for x in (o.get('data') or {}).get('objs',[]) if isinstance(x,dict)]
for it in json.load(open(chk))['look']:
    cid=it['id']; seeds={(m['t'],round(m['p'],5),m['txt'],m.get('vw',1)) for m in it['marks']}
    mine=[x for x in objs if x.get('chk')==cid]
    ch=[]
    for x in sorted(mine,key=lambda x:x.get('t1',0)):
        if x.get('src')!='dw': ch.append(f"   線 {x.get('type')} {x.get('tf')} {d(x['t1'])} {x.get('p1')}"); continue
        key=(x['t1'],round(x['p1'],5),x.get('note'),x.get('vw',1)); v='買' if x.get('vw',1)>0 else '売'
        if x.get('no'): ch.append(f"   消 {d(x['t1'])} {v}{x.get('note')}")
        elif key not in seeds: ch.append(f"   変 {d(x['t1'])} {round(x['p1'],5)} {v}{x.get('note')}")
    note=(w.get(cid) or {}).get('data',{}).get('note')
    print('==',cid[7:],'| 見た' if mine else '| 未', '|',json.dumps(note,ensure_ascii=False))
    if ch or note: print('   自動:',' '.join(f"{d(m['t'])[2:10]}{'買' if m.get('vw',1)>0 else '売'}{m['txt']}" for m in it['marks']))
    for c in ch: print(c)
