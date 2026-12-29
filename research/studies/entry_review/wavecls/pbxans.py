# 12/30 組 P の答えと、数えていない押し・数えた押し 1 の間（時間・幅）を並べる（読むだけ）
import json, os, pandas as pd, numpy as np
os.environ.setdefault('WNAME', 'full20')
exec(open('/home/user/trade-app/research/studies/entry_review/wavecls/h1ma.py').read().split('out = {}')[0])
R = f'{ER}/results/full20'; PX = json.load(open(f'{R}/h1pbx.json')); A = json.load(open(f'{R}/all.json'))
AN = {}
for l in open(f'{ER}/db/whynot_20261230b.jsonl'):
    x = json.loads(l)
    if '-H43P' in x['id']: AN[x['id']] = x['data'].get('note', '')
key = {}
for e in A:
    if e['dup'] == 1:
        for g in ('P1', 'P2'): key[f"EURUSD-H43{g}-" + pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M')] = e
f = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%m-%d %H:%M')
rows = []
for i, n in sorted(AN.items()):
    e = key[i]; px = PX[f"{e['t0']},{e['te']},{e['v']}"]; c = px.get('c1') or px.get('c2'); v = e['v']; a4 = e['a4']
    pb = e['ma'].get('pbx') or []; lo = c['lo']; hi = c['hi']
    ans = '合わせて 1 つ' if any(w in n for w in ('1つ', '一つ', '一個目', '1個目')) and '数え' in n and '【' not in n[:2] or '一つとして' in n else n[1:n.index('】')] if n.startswith('【') else n[:20]
    if pb:
        p1 = pb[0]; gap_h = (p1['t'] - lo[0]) / 60; i0, i1 = HJ.searchsorted(lo[0], 'right'), HJ.searchsorted(p1['t'], 'right')
        mid = (Hh[i0:i1].max() if v > 0 else Hl[i0:i1].min()) if i1 > i0 else None
        up = (v * (mid - max(lo[1], p1['p'], key=lambda z: v * z)) / a4) if mid is not None else None
        dlo = v * (p1['p'] - lo[1]) / a4
    else: p1 = None; gap_h = up = dlo = None
    imp = v * (hi[1] - lo[1]) / a4   # 押しの深さ（その前の高値 → 数えていない押し）
    rows.append((i.split('-H43')[1], ans, f(lo[0]), f(p1['t']) if p1 else '—', None if gap_h is None else round(gap_h, 1), None if up is None else round(up, 2), None if dlo is None else round(dlo, 2), round(imp, 2), f(px['cx'] - 60)))
print('| 件 | 答え | 数えていない押し | 数えた押し 1 | 間の時間 h | 間の戻り ATR4 | 押し 1 − 数えていない ATR4 | 数えていない押しの深さ ATR4 | クロス |')
for r in rows: print('| ' + ' | '.join(str(x) for x in r) + ' |')
print()
print('| 件 | 答え | 押しの前の上げ（前の安値→高値）ATR4 | 上げの時間 h | 高値はクロスの何時間後 | 押しの深さ ÷ 上げ |')
for r in rows:
    i = 'EURUSD-H43' + r[0]; e = key[i]; px = PX[f"{e['t0']},{e['te']},{e['v']}"]; c = px.get('c1') or px.get('c2'); v = e['v']
    P = {}
    for q in P1[:PT.searchsorted(e['te'], 'right')]: P[q[0]] = q
    pv = sorted(P.values(), key=lambda q: q[2]); prev = [q for q in pv if q[1] == -v and q[2] < c['hi'][0]]
    if not prev: print('|', r[0], '|', r[1], '| — |'); continue
    s = prev[-1]; push = v * (c['hi'][1] - s[3]) / e['a4']
    print(f"| {r[0]} | {r[1]} | {push:.2f} | {(c['hi'][0] - s[2]) / 60:.0f} | {(c['hi'][0] - (px['cx'] - 60)) / 60:+.0f} | {v * (c['hi'][1] - c['lo'][1]) / e['a4'] / push if push > 0 else 0:.2f} |")
print()
print('| 件 | 答え | 間の高値がその前の高値を越えた幅 ATR4 | 間の戻り ATR4 | 値段の差 ATR4 |')
for r in rows:
    i = 'EURUSD-H43' + r[0]; e = key[i]; px = PX[f"{e['t0']},{e['te']},{e['v']}"]; c = px.get('c1') or px.get('c2'); v = e['v']; pb = e['ma'].get('pbx') or []
    if not pb: print(f'| {r[0]} | {r[1]} | — | — | — |'); continue
    i0, i1 = HJ.searchsorted(c['lo'][0], 'right'), HJ.searchsorted(pb[0]['t'], 'right'); mid = Hh[i0:i1].max() if v > 0 else Hl[i0:i1].min()
    print(f"| {r[0]} | {r[1]} | {v * (mid - c['hi'][1]) / e['a4']:.2f} | {r[5]} | {r[6]} |")
