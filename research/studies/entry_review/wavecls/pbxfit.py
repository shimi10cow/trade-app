# 12/30 押し 1 の位置を、40 件の答え（組 P・組 Q）と比べる（読むだけ）
# 案 B：クロスの前後 K 時間で一番深い所（買いなら安値）を起点に、そこから T ATR4 以上伸びた後の最初の H1 の押し ＝ 押し 1
import json, os, sys, pandas as pd
os.environ.setdefault('WNAME', 'full20')
exec(open('/home/user/trade-app/research/studies/entry_review/wavecls/h1ma.py').read().split('out = {}')[0])
R = f'{ER}/results/full20'; PX = json.load(open(f'{R}/h1pbx.json')); A = json.load(open(f'{R}/all.json'))
key = {pd.Timestamp(e['t0'] * 60, unit='s').strftime('%Y-%m-%d-%H%M'): e for e in A if e['dup'] == 1}
AN = {}
for l in open(f'{ER}/db/whynot_20261230c.jsonl'):
    x = json.loads(l)
    if '-H43P' in x['id']: AN[x['id'][10:]] = x['data'].get('note', '')
ts = lambda s: int(pd.Timestamp('2000-' + s if len(s) < 12 else s).value // 60e9)
def want(i, e, px):
    c = px.get('c1') or px.get('c2'); pb = e['ma'].get('pbx') or []; n = AN[i]; first = pb[0]['t'] if pb else e['ma']['cur']['i'] - 60
    y = pd.Timestamp(e['t0'] * 60, unit='s').year
    fix = {'PQ1-2003-09-25-1715': first, 'PQ1-2025-12-04-1215': first, 'PQ2-2019-01-21-1615': ts(f'{y}-01-15 10:00'), 'PQ3-2004-05-25-2200': ts(f'{y}-05-25 08:00'), 'PQ1-2012-01-13-1100': None}
    if i in fix: return fix[i]
    if i.startswith('P'):   # 組 P：「数える」なら数えていない押し、それ以外は数えた押し 1
        return c['lo'][0] if '数えていない押しも数える' in n else first
    if i.startswith('PQ1'): return c['lo'][0]      # OK ＝ 足した押しが押し 1
    return c['lo'][0] if i.startswith('PQ2') else first   # Q2 OK ＝ 2 つで 1 つ（前の点で比べる）、Q3 OK ＝ 数えた押し 1
def ruleB(e, px, K, T):
    v, a4 = e['v'], e['a4']; cx = px['cx']; P = {}
    for q in P1[:PT.searchsorted(e['te'], 'right')]: P[q[0]] = q
    pv = sorted(P.values(), key=lambda q: q[2])
    i0, i1 = HJ.searchsorted(cx - 60 - K * 60), HJ.searchsorted(cx - 60 + K * 60, 'right')
    seg = Hl[i0:i1] if v > 0 else Hh[i0:i1]; j = int(seg.argmin() if v > 0 else seg.argmax()); st_t, st_p = int(HJ[i0 + j]), float(seg[j])
    best = None
    for q in pv:
        if q[2] <= st_t: continue
        if q[1] == v: best = q if (best is None or v * (q[3] - best[3]) > 0) else best
        elif best is not None and v * (best[3] - st_p) / a4 >= T: return q[2]
    return e['ma']['cur']['i'] - 60
for K in (3, 6):
    for T in (1.0, 1.5, 2.0, 2.5):
        ok = 0; bad = []
        for i, n in AN.items():
            e = key[i.split('-', 1)[1]]; px = PX[f"{e['t0']},{e['te']},{e['v']}"]; w = want(i, e, px)
            if w is None: continue
            g = ruleB(e, px, K, T); hit = abs(g - w) <= 180; ok += hit
            if not hit: bad.append(i)
        print(f'K={K} T={T} 合う {ok}/{len(AN) - 1}', ' '.join(bad) if len(sys.argv) > 1 else '')
