# 1/1 (あなた「C1・C2 はコードにしていい」): the two cuts decided on 12/31, as marks on every entry (record; nothing is removed here).
#  C1 = 外す 1 番：根拠が H1 の TL だけ（hk が全部 H1 の推進TL）× H1 の 20 と 75 の開き（h1state の gap）3 ATR 以上。
#  C2 = カット 2：根拠の水平線を、触れた後〜入るまで（t0 の H1 足〜te）に H1 の終値で線の向こうに閉じた（review44 の B と同じ）。TL には付けない。
#   記録：c2n＝向こうで閉じた H1 の本数、c2b＝一番深く閉じた深さ（ATR4）、c2r＝続けて閉じた一番長い本数（後で「少しなら許す」に変えられるように）。
#  使い方：WNAME=<results の名前> SYM=<通貨> python3 wavecls/cuts.py → results/<WNAME>/cuts.json（"te,v" → {c1, c2, c2n, c2b, c2r}）。外すのは後の集計で CUT1=1 / CUT2=1。
import json, os, sys, numpy as np, pandas as pd
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
sys.path.insert(0, SP); from rvlib import server_to_jst_min
W = os.environ.get('WNAME', 'eu21c'); S = os.environ.get('SYM', 'EURUSD'); R = f'{ER}/results/{W}'
A = json.load(open(f'{R}/all.json')); HS = json.load(open(f'{R}/h1state.json')) if os.path.exists(f'{R}/h1state.json') else {}
m = pd.read_pickle(f'{SP}/{S}_long_server.pkl'); X = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
J = np.asarray(server_to_jst_min(pd.DatetimeIndex(X.index)) + 60); C = X.c.values   # H1 bar END times (JST), as review44
def tlh1(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    return len(tl) == len(ks) and {k.split()[-1] for k in tl} == {'H1'}
out = {}
for e in A:
    k = f"{e['te']},{e['v']}"; g = (HS.get(k) or {}).get('gap')
    r = dict(c1=int(tlh1(e) and (g or 0) >= 3), c2=0, c2n=0, c2b=None, c2r=0)
    hz = [x['p'] for x in e.get('gx') or [] if 'p1' not in x and 'p' in x]
    a, b = J.searchsorted(e['t0'], 'right'), J.searchsorted(e['te'], 'right')
    if hz and b > a:
        v = e['v']; a4 = e.get('a4') or (e['R'] / e['Ra4'] if e.get('R') and e.get('Ra4') else None)
        best = None
        for p in hz:
            d = -v * (C[a:b] - p); x = d > 0; run = cur = 0
            for y in x: cur = cur + 1 if y else 0; run = max(run, cur)
            t = (int(x.sum()), float(d.max() / a4) if a4 else None, run)
            if best is None or t[:1] > best[:1] or (t[0] == best[0] and (t[1] or 0) > (best[1] or 0)): best = t
        r.update(c2=int(best[0] > 0), c2n=best[0], c2b=round(best[1], 3) if best[1] is not None else None, c2r=best[2])
    out[k] = r
# 1/1 A2（あなた「ずれたら両方入って大丈夫。ただ、どれだけ入っているかは見たい」）: hours to the nearest opposite entry — before the entry (known at the time) and after it (analysis only)
TE = np.array(sorted({(e['te'], e['v']) for e in A}))
for k, r in out.items():
    te, v = map(int, k.split(',')); o = TE[TE[:, 1] == -v][:, 0]
    bf = o[o <= te]; af = o[o > te]
    r['oppb'] = round((te - int(bf[-1])) / 60, 2) if len(bf) else None; r['oppa'] = round((int(af[0]) - te) / 60, 2) if len(af) else None
json.dump(out, open(f'{R}/cuts.json', 'w'))
n = len(out); c1 = sum(x['c1'] for x in out.values()); c2 = sum(x['c2'] for x in out.values())
ok = {f"{e['te']},{e['v']}": e.get('mfe', 0) >= 2 for e in A}
p = lambda ks: f"{100 * np.mean([ok[k] for k in ks]):.0f}%" if ks else '-'
print(W, S, '入り', n, '2R', p(list(out)), '| C1', c1, p([k for k, x in out.items() if x['c1']]), '| C2', c2, p([k for k, x in out.items() if x['c2']]),
      '| 両方外した残り', p([k for k, x in out.items() if not (x['c1'] or x['c2'])]))
