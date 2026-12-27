# 12/27 (user: 「今出してるやつは、どれくらいの期間で起きてるん？14 とかにしたら全部切れるんじゃないの？10 とかでもいい」): days from the
#  neck break (first H4 close beyond the neck after the 2nd low) to the entry, for the double bottoms the user judged (DB, DB2, DB3)
#  and for all of wide_dbr. Run inside cand_v7's set-up. Out: results/db_days.json
import os, json, re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cand_v7.py')).read().split("for name,a,b in WIN: E_+=episodes")[0]
exec(src)
import numpy as np
N={}
for l in open('db/whynot_20261227p.jsonl'):
    try: y=json.loads(l[l.index('{'):]); N[y['id']]=y['data']
    except: pass
E={(e['te'],e['v']):e for e in json.load(open('results/wide_dbr/wide.json'))}
def days(x):
    v=x['v']; hh,cc=(Hh,Hc) if v>0 else (-Hl,-Hc); ka,kb=HJ.searchsorted(x['ta']),HJ.searchsorted(x['tb']); neck=hh[ka:kb+1].max()
    k=kb+1
    while k<len(cc) and cc[k]<=neck: k+=1
    return (E[(x['te'],v)]['t0']-HJ[k])/1440
out=[]
for f,c in (('db_pick','chk_db_20261227'),('db_pick50','chk_db50_20261227'),('db_pick3','chk_db3_20261227')):
    for pk,it in zip(json.load(open(f'results/{f}.json')),json.load(open(f'results/{c}.json'))):
        note=(N.get(it['id']) or {}).get('note') or ''
        if not note: continue
        good=note.startswith('きれいなダブルボトム') or note.startswith('【きれいなダブルボトム')
        out.append(dict(id=it['id'],good=good,days=round(float(days(pk)),1),mfe=pk['mfe'],note=note[:60]))
allx=[dict(te=x['te'],v=x['v'],mfe=x['mfe'],days=round(float(days(x)),1)) for x in json.load(open('results/wide_dbr/db.json'))]
json.dump(dict(judged=out,all=allx),open('results/db_days.json','w'),ensure_ascii=False); print(len(out),len(allx))
