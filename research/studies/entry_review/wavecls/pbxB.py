# 12/30 案 B：数えていない押し（クロス付近）を数えるかを、伸び具合と押しの安値の位置（クロスの何時間前・後）で決める。40 件の答えで確かめる（読むだけ）
import json, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; R = f'{ER}/results/full20'
PX = json.load(open(f'{R}/h1pbx.json')); P2 = json.load(open(f'{R}/h1pbx2.json')); A = json.load(open(f'{R}/all.json'))
key = {pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M'): e for e in A if e['dup'] == 1}
AN = {}
for l in open(f'{ER}/db/whynot_20261230c.jsonl'):
    x = json.loads(l)
    if '-H43P' in x['id']: AN[x['id'][10:]] = x['data'].get('note', '')
FIX = {'P1-2019-03-19-0145': 0, 'PQ1-2003-09-25-1715': 0, 'PQ1-2025-12-04-1215': 0, 'PQ2-2019-01-21-1615': 0, 'PQ3-2004-05-25-2200': 1}
rows = []
for i, n in AN.items():
    if i == 'PQ1-2012-01-13-1100': continue
    e = key[i.split('-', 1)[1]]; k = f"{e['t0']},{e['te']},{e['v']}"; px = PX[k]; q = P2[k]; c = px.get('c1') or px.get('c2')
    y = FIX.get(i, (1 if '数えていない押しも数える' in n else 0) if i.startswith('P1') or i.startswith('P2') else 1 if i.startswith('PQ1') else 0)
    cx = px['cx'] - 60
    rows.append(dict(id=i, y=y, push=q.get('push'), lo=(c['lo'][0] - cx) / 60, hi=(c['hi'][0] - cx) / 60, near=q.get('near'), over=q.get('over'), now=int(q['cls'] == '数える'), sgn=round(e['v'] * (((e['ma'].get('pbx') or [{}])[0].get('p') or e['ma']['cur']['p']) - c['lo'][1]) / e['a4'], 2), dep=round(e['v'] * (c['hi'][1] - c['lo'][1]) / e['a4'], 2)))
D = pd.DataFrame(rows).sort_values(['y', 'push'])
print(D.to_string(index=False))
print('今の決め方 合う', (D.now == D.y).sum(), '/', len(D))
# 案 B：上げ P 以上 かつ 次の押しが S ATR4 以上 上（売りなら下）なら数える。次の押しの方が深い・同じぐらいなら 1 つの押し
for P, S in ((2.0, 0.5), (2.0, 0.3), (1.5, 0.5), (2.5, 0.5)):
    D['b'] = ((D.push >= P) & (D.sgn >= S)).astype(int); print(f'案B 上げ{P} 差{S} 合う', (D.b == D.y).sum(), '/', len(D), '外れ', ' '.join(D[D.b != D.y].id))
# 全体（keep2a のクロス後 683 件）で何件が数えるになるか
import collections
PB = json.load(open(f'{R}/h1pbx2.json')); cnt = collections.Counter()
for e in A:
    k = f"{e['t0']},{e['te']},{e['v']}"
    if k not in PB or e['dup'] != 1: continue
    q = PB[k]
    if q['cls'] == 'なし': cnt['形なし'] += 1; continue
    c = PX[k].get('c1') or PX[k].get('c2'); nx = ((e['ma'].get('pbx') or [{}])[0].get('p') or e['ma']['cur']['p'])
    b = q['push'] >= 2.0 and e['v'] * (nx - c['lo'][1]) / e['a4'] >= 0.5; cnt[('今', q['cls'] == '数える', '案B', b)] += 1
print(cnt)
