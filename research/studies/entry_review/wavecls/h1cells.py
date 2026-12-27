# 12/27 (user: 「1時間から削っていってもいい。1時間の根拠のやつ全部見てみてもいい、波自体を根拠ごとに。1時間精査でいい」): every H1 cell
#  (target wave of the entry view x the opposite view) on the standard (results/wide_std, 1644), all and by ground, 2R with even / odd years.
#  Hold-out years left out. → results/h1cells_wide_std.md
import json, pandas as pd, collections
ER='/home/user/trade-app/research/studies/entry_review'
yr=lambda t: pd.Timestamp(int(t)*60,unit='s').year
L=[x for x in json.load(open(f'{ER}/results/wide_std/labels.json')) if yr(x['te']) not in (2008,2015,2020)]
own=lambda x: x['lab']['H1']['own']['n'] if x['lab']['H1']['own'] else None
opp=lambda x: x['lab']['H1']['opp']['n'] if x['lab']['H1']['opp'] else None
tg=lambda x: None if own(x) is None else (own(x) if own(x)%2 else own(x)+1)
nm=lambda z: 'なし' if z is None else str(z)
r=lambda a: f"{round(100*sum(x['mfe']>=2 for x in a)/len(a))}%（{len(a)}）" if a else '-'
eo=lambda a: f"{r([x for x in a if yr(x['te'])%2==0])}／{r([x for x in a if yr(x['te'])%2])}"
G=['出入口','前の高値','砦','2回止まった','ダブルボトムのネック','推進TL H1','推進TL H4','推進TL D1']
base=sum(x['mfe']>=2 for x in L)/len(L)
C=collections.defaultdict(list)
for x in L: C[(tg(x),opp(x))].append(x)
key=lambda k: (99 if k[0] is None else k[0], 99 if k[1] is None else k[1])
out=[f'# 1時間のマス × 根拠（基準 wide_std {len(L)} 件、取ってある年を除く、全体 2R {round(100*base)}%）','',
     '狙う波＝入る向きの 1時間の波（偶数は次の奇数）。反対＝反対の目線の波。セル＝2R（件数）。偶／奇＝偶数年／奇数年。','',
     '| 狙う波 | 反対 | 全部 | 偶／奇 | '+' | '.join(G)+' |','|'+'---|'*(len(G)+4)]
for k in sorted(C,key=key):
    a=C[k]
    if len(a)<10: continue
    out.append(f"| {nm(k[0])} | {nm(k[1])} | {r(a)} | {eo(a)} | "+' | '.join(r([x for x in a if g in x['line']]) for g in G)+' |')
out.append(f"| 全体 | | {r(L)} | {eo(L)} | "+' | '.join(r([x for x in L if g in x['line']]) for g in G)+' |')
out+=['','## 狙う波だけ（反対を問わず）','','| 狙う波 | 全部 | 偶／奇 | '+' | '.join(G)+' |','|'+'---|'*(len(G)+3)]
T=collections.defaultdict(list)
for x in L: T[tg(x)].append(x)
for k in sorted(T,key=lambda z: 99 if z is None else z):
    a=T[k]; out.append(f"| {nm(k)} | {r(a)} | {eo(a)} | "+' | '.join(r([x for x in a if g in x['line']]) for g in G)+' |')
open(f'{ER}/results/h1cells_wide_std.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
