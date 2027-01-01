# 1/1 h1pb: あなた「ボタンを押していくだけなので、気になる所をいっぱい（50 件ぐらい）上げて」（波の数えの模索：短い押しが 2 波・4 波になった所）。
#  今の 6 通貨の入り（dup==1・H4 自分の向き 4・6 波・H1 MA クロス済み）ごとに、入りの時点の H1 の印（vnow.snapshot、今の数え）から、決まった偶数の波（押し）を拾う：
#  1 つ前の奇数の印 → 偶数の印 の本数・深さ（H1 ATR）・その後の伸び（次の奇数の印が前の奇数の印をどれだけ越えたか、H1 ATR、まだなければ None）。
#  出力 results/<dir>/h1pb.json {"te,v": [{n, to, po, te_, pe, bars, depth, push, t3, p3}]}。使い方：python3 h1pb.py AUDJPY
import os, sys, json, time, re
SYM = sys.argv[1]; os.environ['SYM'] = SYM
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'waves')); sys.path.insert(0, HERE)
import vnow, pagetime
from tlamp import bars
D = {'EURUSD': 'eu21c', 'EURJPY': 'ej21', 'CADJPY': 'cj21', 'AUDJPY': 'aj21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21'}[SYM]
R = os.path.join(HERE, '..', 'results', D); A = json.load(open(f'{R}/all.json'))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
E = [e for e in A if e['dup'] == 1 and own(e, 'H4') in (4, 6) and e['ma'].get('x')]
(J, H, L, A1), _ = bars(SYM)
atr = lambda t: A1[max(0, J.searchsorted(t) - 1)]
num = lambda s: int(re.match(r'\d+', s).group()) if re.match(r'\d+', s) else None
out = {}; t0 = time.time()
for e in E:
    te = e['te']; now = te if pagetime.usdst(te) else te - 60
    M = [m for m in vnow.snapshot(now)['H1'] if m['vw'] == e['v'] and m['t'] <= te]
    o = [i for i, m in enumerate(M) if m['txt'] == '起点']; W = M[o[-1]:] if o else M
    W = [m for m in W if m['txt'] == '起点' or num(m['txt']) is not None]
    P = []
    for i, m in enumerate(W):
        n = num(m['txt'])
        if n is None or n % 2 or '（' in m['txt'] or i == 0: continue
        a = W[i - 1]; b = W[i + 1] if i + 1 < len(W) else None; at = atr(a['t'])
        push = e['v'] * (b['p'] - a['p']) / at if b is not None and '（' not in b['txt'] else None
        P.append(dict(n=n, to=a['t'], po=a['p'], te_=m['t'], pe=m['p'], bars=round((m['t'] - a['t']) / 60), depth=round(e['v'] * (a['p'] - m['p']) / at, 2), push=None if push is None else round(push, 2)))
    out[f"{te},{e['v']}"] = P
json.dump(out, open(f'{R}/h1pb.json', 'w')); print(SYM, len(out), f'{time.time() - t0:.0f}s')
