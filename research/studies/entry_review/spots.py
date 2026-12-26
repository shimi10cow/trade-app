# 12/26 (user): only the places worth asking, per timeframe. Candidates = every 押し安値 break and how it ended
# (flip = re-new-low confirmed / cont = new record high first), plus very long trends.
import json, pandas as pd, random
SP='/tmp/claude-0/s/784052288241/scratchpad'
HOLD={2008,2015,2020}
def ts(t): return pd.Timestamp(t*60,unit='s')
PRE={'W1':40*7,'D1':70,'H4':8}; POST={'W1':16*7,'D1':25,'H4':4}
out={}
for tf,f in [('W1','dwave_W1.json'),('D1','dwave.json'),('H4','dwave_H4.json')]:
    M=json.load(open(f'{SP}/long20/{f}'))['marks']; C=[]
    for i,m in enumerate(M):
        if not (m['txt'].startswith('押し安値を割った（') or m['txt'].startswith('戻り高値を超えた（')): continue
        res=next((x for x in M[i+1:] if '確定' in x['txt'] or '数え直さない' in x['txt'] and 'が' in x['txt']),None)
        if not res: continue
        kind='flip' if '確定' in res['txt'] else 'cont'
        a=m['t']-PRE[tf]*1440; b=res['t']+POST[tf]*1440
        if any(y in HOLD for y in range(ts(a).year,ts(b).year+1)): continue
        C.append(dict(tf=tf,kind=kind,a=a,b=b,brk=m['t'],res=res['t'],up=m['txt'].startswith('押し'),days=(res['t']-m['t'])/1440))
    for m in M:
        if '転換（ダウ）' in m['txt']:
            a=m['t']-PRE[tf]*1440; b=m['t']+6*1440
            if any(y in HOLD for y in range(ts(a).year,ts(b).year+1)): continue
            C.append(dict(tf=tf,kind='dow',a=a,b=b,brk=m['t'],res=m['t'],up=m['txt'].startswith('下降'),days=0))
    # long trends: wave numbers >= 13 on D1 / 9 on W1 / 13 on H4
    out[tf]=C
    print(tf,len(C),sum(c['kind']=='cont' for c in C))
json.dump(out,open(f'{SP}/long20/spots_all.json','w'))
