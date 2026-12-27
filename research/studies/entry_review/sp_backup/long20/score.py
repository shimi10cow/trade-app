# compare the user's final points (page) with the current auto count: numbers only, same price (±0.0005) and the same label
import json, pandas as pd, sys
SP='/tmp/claude-0/s/784052288241/scratchpad/long20/'
d=lambda t: pd.Timestamp(t*60,unit='s').strftime('%Y-%m-%d')
MK={'W1':json.load(open(SP+'dwave_W1.json'))['marks'],'D1':json.load(open(SP+'dwave.json'))['marks'],'H4':json.load(open(SP+'dwave_H4.json'))['marks']}
objs=[]
for ln in open('/home/user/trade-app/research/studies/entry_review/db/areas_20261226c.jsonl'):
    ln=ln[ln.find('{'):]
    try: o=json.loads(ln)
    except Exception: continue
    objs+=[x for x in (o.get('data') or {}).get('objs',[]) if isinstance(x,dict)]
EDIT={'EURUSD-DWD1-2005-01-07-b','EURUSD-DWD1-2006-11-10-b','EURUSD-DWD1-2010-08-20-b','EURUSD-DWW1-2017-07-24-b','EURUSD-DWW1-2018-08-06-b','EURUSD-DWW1-2022-11-21-b','EURUSD-DWW1-2023-09-25-b','EURUSD-DWW1-2006-04-24-b','EURUSD-DWW1-2025-04-07-b','EURUSD-DWW1-2026-03-09-b'}
tot=ok=0; TOL={'W1':10080,'D1':2*1440,'H4':480}
ONLY=sys.argv[1] if len(sys.argv)>1 else ''
for cid in sorted(EDIT):
    tf=cid.split('-')[1][2:]; U=[x for x in objs if x.get('chk')==cid and x.get('src')=='dw' and not x.get('no') and str(x.get('note','')).isdigit()]
    if not U or ONLY not in cid: continue
    a=min(x['t1'] for x in U)-3*1440; b=max(x['t1'] for x in U)+3*1440
    A=[m for m in MK[tf] if a<=m['t']<=b and m['txt'].isdigit()]
    miss=[f"{d(x['t1'])}={x['note']}" for x in U if not any(abs(m['t']-x['t1'])<=TOL[tf] and m['txt']==x['note'] for m in A)]
    extra=[f"{d(m['t'])}={m['txt']}" for m in A if not any(abs(m['t']-x['t1'])<=TOL[tf] and m['txt']==x['note'] for x in U)]
    tot+=len(U); ok+=len(U)-len(miss)
    print(cid[9:], f'{len(U)-len(miss)}/{len(U)}', '違う(あなた):',miss, ' 自動だけ:',extra)
print('一致',ok,'/',tot)
