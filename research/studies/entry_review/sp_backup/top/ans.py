# all current answers → (S, te_min, v, (t1,t2) or None); H4 lines and 'entry-quality' comments left out
import json, pandas as pd
ER='/home/user/trade-app/research/studies/entry_review'
W={json.loads(l)['id']:json.loads(l)['data'] for l in open(f'{ER}/db/whynot_20270101t.jsonl')}
O={}
for l in open(f'{ER}/db/areas_20270101t.jsonl'):
    for o in json.loads(l)['data'].get('objs',[]):
        if o.get('chk') and o.get('tf')=='H1' and not o.get('no') and not o.get('kn') and o.get('type')=='t': O[o['chk']]=o
IT={}
for S in ('AUDJPY','EURUSD'):
    for tag in ('pb3','pb4'):
        for it in json.load(open(f'{ER}/results/chk_{tag}_{S}_20270101.json')): IT[it['id']]=it
ANS={}
for i,it in IT.items():
    w=W.get(i); 
    if not w: continue
    nt=w.get('note') or ''; S=i[:6]
    ln=[l for l in it['lns'] if l['lab'].startswith('調整')]
    key=(S,it['te'] if 'te' in it else None,it.get('v'))
    if i in O: val=(O[i]['t1'],O[i]['t2'])
    elif nt.startswith('この線で良い') and ln: val=(ln[0]['ta'],ln[0]['tb'])
    elif nt.startswith('線はいらない') or '引けない' in nt: val=None
    else: continue
    ANS[i]=(S,val)
if __name__=='__main__':
    print(len(ANS), sum(v[1] is None for v in ANS.values())); print(list(IT.values())[0].keys())
import re
def entries():
    out=[]
    for i,(S,val) in ANS.items():
        t=IT[i]['pts'][1]['c'][0]['t']; m=re.search(r'(\d{4}-\d\d-\d\d \d\d:\d\d) (買い|売り)',t)
        out.append((S,pd.Timestamp(m.group(1)).value//60_000_000_000,1 if m.group(2)=='買い' else -1,val,i))
    return out
