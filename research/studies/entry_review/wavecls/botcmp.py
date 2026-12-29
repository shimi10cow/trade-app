# 12/29 the M15 bottom three ways (user: 「24 時間パターンと B と俺のイメージで差分があるところを何個かピックアップ」): 今 (trign_m: lowest of the 24 h), B (trigbot1: deepest beyond the line),
#  イメージ (trigbot2: the latest low, after the last fixed high). 1.9 ATR7, 4 years → results/botcmp_4y.md, SP/botkeys.json
import json, collections, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'; YS=(2010,2013,2017,2023)
R={n:{(e['v'],e['t0']):e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))} for n,d in (('今','trign_m'),('B','trigbot1'),('イメージ','trigbot2'))}
def cell(g):
    if not g: return '—'
    p=sum(e['mfe']>=2 for e in g)/len(g); return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f}"
L=['# M15 の底の取り方 3 つ（1.9 ATR7、4 年）','','| | 2R（件数）1 回あたり |','|---|---|']+[f'| {n} | {cell(list(R[n].values()))} |' for n in R]
keys=set().union(*[set(r) for r in R.values()]); pat=collections.defaultdict(list)
for k in keys:
    te={n:(R[n][k]['te'] if k in R[n] else None) for n in R}
    a,b,c=te['今'],te['B'],te['イメージ']
    p=('3 つ同じ' if a==b==c else '今と B が同じ・イメージだけ違う' if a==b else '今とイメージが同じ・B だけ違う' if a==c else 'B とイメージが同じ・今だけ違う' if b==c else '3 つとも違う')
    pat[p].append(k)
L+=['','| 同じ触れで | 件数 | 今 | B | イメージ |','|---|---|---|---|---|']
for p,ks in sorted(pat.items(),key=lambda x:-len(x[1])):
    L.append(f'| {p} | {len(ks)} | '+' | '.join(cell([R[n][k] for k in ks if k in R[n]]) for n in R)+' |')
json.dump({p:ks for p,ks in pat.items()},open(f'{SP}/botkeys.json','w'))
W=[('2010-04-09 23:00',1),('2010-09-13 10:00',1),('2010-11-04 05:00',1),('2013-09-17 04:00',1),('2013-10-29 19:15',-1),('2017-04-11 16:30',1),('2023-07-12 20:45',1)]
ts=lambda m: pd.Timestamp(int(m-15)*60_000_000_000).strftime('%m-%d %H:%M')
L+=['','## 入らなかった 7 件（触れの前後 10 時間で入った物）','','| 触れた | 今 | B | イメージ |','|---|---|---|---|']
for s,v in W:
    t=int(pd.Timestamp(s).value//60_000_000_000)+15
    L.append(f"| {s} {'買' if v>0 else '売'} | "+' | '.join('、'.join(f"{ts(e['te'])}（{'2R 届いた' if e['mfe']>=2 else '届かず'}）" for e in R[n].values() if e['v']==v and -600<=e['te']-t<=1440) or '入らない' for n in R)+' |')
open('results/botcmp_4y.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
