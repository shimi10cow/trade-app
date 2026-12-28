# 12/28 tables of the H1 MA record (h1ma.py, definition C) on the standard (results/wide_std, 1644). → results/h1ma_tables_wide_std.md
import json, pandas as pd, collections
ER='/home/user/trade-app/research/studies/entry_review'
yr=lambda t: pd.Timestamp(int(t)*60,unit='s').year
H=json.load(open(f'{ER}/results/wide_std/h1ma.json'))
L=[dict(x, ma=H[f"{x['te']},{x['v']}"]) for x in json.load(open(f'{ER}/results/wide_std/labels.json')) if yr(x['te']) not in (2008,2015,2020)]
r=lambda a: f"{round(100*sum(x['mfe']>=2 for x in a)/len(a))}%（{len(a)}）" if a else '-'
row=lambda n,a: f"| {n} | {r(a)} | {r([x for x in a if yr(x['te'])%2==0])} | {r([x for x in a if yr(x['te'])%2])} |"
hd=['| 分け | 2R（件数） | 偶数年 | 奇数年 |','|---|---|---|---|']
own=lambda x: x['lab']['H1']['own']['n'] if x['lab']['H1']['own'] else None
opp=lambda x: x['lab']['H1']['opp']['n'] if x['lab']['H1']['opp'] else None
tg=lambda x: None if own(x) is None else (own(x) if own(x)%2 else own(x)+1)
nm=lambda z: 'なし' if z is None else str(z)
out=[f'# 1時間の移動平均線（20・75）の記録（基準 {len(L)} 件、取ってある年を除く）','']
def sec(t,keyf,order=None):
    global out; out+=[f'## {t}','']+hd; G=collections.defaultdict(list)
    for x in L:
        k=keyf(x)
        if k is not None: G[k].append(x)
    for k in (order or sorted(G)): 
        if k in G: out.append(row(k,G[k]))
    out.append('')
sec('そろった（20 が 75 より入る向き、かつ 75 の傾きが 0 以上）',lambda x:'そろった' if x['ma']['ok'] else ('クロスだけ（傾き逆）' if x['ma']['x'] else ('傾きだけ（クロス逆）' if x['ma']['sl']>=0 else '両方逆')),['そろった','クロスだけ（傾き逆）','傾きだけ（クロス逆）','両方逆'])
sec('値段の位置',lambda x:x['ma']['pos'],['両方より上','間','両方より下'])
b=lambda z,E: next(f'{E[i]}〜{E[i+1]}' for i in range(len(E)-1) if E[i]<=z<E[i+1])
sec('20 からの離れ（1時間 ATR）',lambda x:b(x['ma']['d20'],[-99,-1,0,1,2,3,99]),[f'{a}〜{c}' for a,c in zip([-99,-1,0,1,2,3],[-1,0,1,2,3,99])])
sec('クロスから何本（クロスあり）',lambda x:b(x['ma']['nb'],[0,10,25,50,100,9999]) if x['ma']['x'] else None,[f'{a}〜{c}' for a,c in zip([0,10,25,50,100],[10,25,50,100,9999])])
sec('クロスから何回目の押し（ダウ、クロスあり）',lambda x:(str(x['ma']['pba']) if x['ma']['pba']<5 else '5 以上') if x['ma']['x'] else None)
sec('今の押しの深さ（クロスあり）',lambda x:x['ma']['dep'][-1] if x['ma']['x'] else None,['届かない','20 まで','75 まで'])
sec('押しの回数 × 今の押しの深さ（クロスあり）',lambda x:f"{min(x['ma']['pba'],3)}{'' if x['ma']['pba']<3 else ' 以上'} 回目・{x['ma']['dep'][-1]}" if x['ma']['x'] else None)
sec('前の押しで 20 まで届いた回数（B、クロスあり）',lambda x:(str(x['ma']['b20']) if x['ma']['b20']<3 else '3 以上') if x['ma']['x'] else None)
out+=['## 1時間のマス × そろった／値段の位置','','| マス | 全部 | そろった | そろっていない | 両方より上 | 間 | 両方より下 |','|---|---|---|---|---|---|---|']
C=collections.defaultdict(list)
for x in L: C[(tg(x),opp(x))].append(x)
for k in sorted(C,key=lambda k:(99 if k[0] is None else k[0],99 if k[1] is None else k[1])):
    a=C[k]
    if len(a)<30: continue
    out.append(f"| {nm(k[0])}×{nm(k[1])} | {r(a)} | {r([x for x in a if x['ma']['ok']])} | {r([x for x in a if not x['ma']['ok']])} | "+' | '.join(r([x for x in a if x['ma']['pos']==p]) for p in ('両方より上','間','両方より下'))+' |')
out.append(f"| 全体 | {r(L)} | {r([x for x in L if x['ma']['ok']])} | {r([x for x in L if not x['ma']['ok']])} | "+' | '.join(r([x for x in L if x['ma']['pos']==p]) for p in ('両方より上','間','両方より下'))+' |')
open(f'{ER}/results/h1ma_tables_wide_std.md','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
