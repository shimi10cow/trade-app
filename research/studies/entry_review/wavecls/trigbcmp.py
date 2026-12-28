# 12/28 TRIGB=1 (the bottom from the start of the move into the line; a TL compared at each bar's time) vs TRIGB=0, both 1.9 ATR7, 4 years → results/trigb_4y.md
import json, statistics as st, pandas as pd
SP='/tmp/claude-0/s/784052288241/scratchpad'; YS=(2010,2013,2017,2023)
ld=lambda d:[e for y in YS for e in json.load(open(f'{SP}/{d}/wide_{y}.json'))]
A,B=ld('trign_m'),ld('trignb'); KA={(e['v'],e['t0']):e for e in A}; KB={(e['v'],e['t0']):e for e in B}
def cell(g):
    if not g: return '—'
    p=sum(e['mfe']>=2 for e in g)/len(g); return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f}"
kind=lambda e:'ダブル' if 'ダブル' in e['trig'] else 'ダウ転換'
tl=lambda e:'TL' if any('TL' in z for z in e['line'].split('・')) else '水平線'
L=['# 底の取り方を直した（TRIGB=1）前と後（1.9 ATR7、4 年）','','| | 前 | 後 |','|---|---|---|',f'| 全体 | {cell(A)} | {cell(B)} |']
for nm,f in (('ダウ転換',lambda e:kind(e)=='ダウ転換'),('ダブル',lambda e:kind(e)=='ダブル'),('水平線',lambda e:tl(e)=='水平線'),('TL',lambda e:tl(e)=='TL')):
    L.append(f'| {nm} | {cell([e for e in A if f(e)])} | {cell([e for e in B if f(e)])} |')
for g in ('出入口','前の高値','2回止まった','砦','ダブルボトムのネック','推進TL H1','推進TL H4','推進TL D1'):
    L.append(f"| {g} | {cell([e for e in A if g in e['line'].split('・')])} | {cell([e for e in B if g in e['line'].split('・')])} |")
same=[k for k in KA if k in KB and KA[k]['te']==KB[k]['te']]; diff=[k for k in KA if k in KB and KA[k]['te']!=KB[k]['te']]
ao=[KA[k] for k in KA if k not in KB]; bo=[KB[k] for k in KB if k not in KA]
L+=['','| 同じ触れ | 件数 | 前 2R | 後 2R |','|---|---|---|---|',f'| 同じ足で入った | {len(same)} | {cell([KA[k] for k in same])} | {cell([KB[k] for k in same])} |',
    f'| 入る足が変わった | {len(diff)} | {cell([KA[k] for k in diff])} | {cell([KB[k] for k in diff])} |',
    f'| 前だけ入った（後は入らない） | {len(ao)} | {cell(ao)} | — |',f'| 後だけ入った（前は入らない） | {len(bo)} | — | {cell(bo)} |']
if diff:
    dt=[(KB[k]['te']-KA[k]['te'])/60 for k in diff]; L.append(f'\n入る足が変わった物：後の方が早い {sum(d<0 for d in dt)}・遅い {sum(d>0 for d in dt)}、中央 {st.median(dt):+.1f} 時間')
L.append(f"\n損切り幅（中央、ATR4）：前 {st.median(e['Ra4'] for e in A):.2f}・後 {st.median(e['Ra4'] for e in B):.2f}。後だけ入った物：{st.median(e['Ra4'] for e in bo):.2f}" if bo else '')
W=[('2010-04-09 23:00',1),('2010-09-13 10:00',1),('2010-11-04 05:00',1),('2013-09-17 04:00',1),('2013-10-29 19:15',-1),('2017-04-11 16:30',1),('2023-07-12 20:45',1)]
L+=['','## 入らなかった 7 件','','| 触れた | 後 |','|---|---|']
for s,v in W:
    t=int(pd.Timestamp(s).value//60_000_000_000)+15; c=[e for e in B if e['v']==v and abs(e['t0']-t)<=60]
    ts=lambda m: pd.Timestamp(int(m-15)*60_000_000_000).strftime('%m-%d %H:%M')
    L.append(f"| {s} {'買' if v>0 else '売'} | " + ('、'.join(f"{ts(e['te'])} {e['trig']}・2R {'届いた' if e['mfe']>=2 else '届かず'}（最大 {e['mfe']:.1f}R）・出入口の大きさ {e['nk'].get('pr')}" for e in c) if c else '入らない') + ' |')
open('results/trigb_4y.md','w').write('\n'.join(L)+'\n'); print('\n'.join(L))
