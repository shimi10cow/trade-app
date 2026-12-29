# 12/30 案 C：コメントの理由（2004-02-06「まだトレンドが出る前、MA も逆、20 と 75 が一回開いた後…」、2009-07-22「クロスしてから…ちゃんと開いて、1 つ目の押し」）
#  → 数えていない押しの所で、20 と 75 の開き（ATR1 単位）と 75 の向きを見る（読むだけ）
import json, os, pandas as pd
os.environ.setdefault('WNAME', 'full20')
exec(open('/home/user/trade-app/research/studies/entry_review/wavecls/h1ma.py').read().split('out = {}')[0])
exec(open('pbxB.py').read().split('D = pd.DataFrame')[0].split("import json, pandas as pd")[1])
X = []
for r in rows:
    e = key[r['id'].split('-', 1)[1]]; k = f"{e['t0']},{e['te']},{e['v']}"; px = PX[k]; c = px.get('c1') or px.get('c2'); v = e['v']
    j = HJ.searchsorted(c['lo'][0]); h = HJ.searchsorted(c['hi'][0])   # 押しの安値の足・その前の高値の足
    r['gap_lo'] = round(float(v * (M20[j] - M75[j]) / A1[j]), 2); r['gap_hi'] = round(float(v * (M20[h] - M75[h]) / A1[h]), 2)
    r['sl75'] = round(float(v * (M75[j] - M75[j - 5]) / A1[j]), 2)
D = pd.DataFrame(rows).sort_values(['y', 'gap_lo'])
print(D[['id', 'y', 'now', 'push', 'sgn', 'gap_hi', 'gap_lo', 'sl75']].to_string(index=False))
# 案 D：今の決め方 ＋「次の押しが同じ高さか、もっと深い（sgn <= 0）なら 1 つの押し」
D['d'] = ((D.now == 1) & (D.sgn > 0)).astype(int); print('案D 合う', (D.d == D.y).sum(), '/', len(D), '外れ', ' '.join(D[D.d != D.y].id))
import collections; PB = json.load(open(f'{R}/h1pbx2.json')); cnt = collections.Counter()
for e in A:
    k = f"{e['t0']},{e['te']},{e['v']}"
    if k not in PB or e['dup'] != 1 or PB[k]['cls'] != '数える': continue
    c = PX[k].get('c1') or PX[k].get('c2'); nx = ((e['ma'].get('pbx') or [{}])[0].get('p') or e['ma']['cur']['p'])
    cnt['数えないに変わる' if e['v'] * (nx - c['lo'][1]) <= 0 else '数えるのまま'] += 1
print(cnt)
