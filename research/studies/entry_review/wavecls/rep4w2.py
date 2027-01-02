"""1/2 あなた「H1 の 7 波以上は切っていい。切るなら 5 波以上では？ 5 波を見たい。押しのタイミングは 4 回以上をまとめず、5・6・7・8…で下がらないか見たい」: H4 押し 4 波の中で、H1 の波を 1 つずつ、クロスから何回目の押しかを 1 つずつ。読むだけ。"""
import runpy, io, contextlib, datetime
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4w.py')
L4, MA, r, yr = G['L4'], G['MA'], G['r'], G['yr']
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else (f"（{round(r(L))}%）" if L else '—')
out = ['# H4 押し 4 波：H1 の波・押しの回数を 1 つずつ（11 通貨、1/2）', '', 'スプ込み 2R。30 件未満は（　）。', '', '## H1 の波（奇数＝推進、偶数＝押し）', '', '| H1 の波 | 入り | 2R | 前半〜2014 | 後半 2015〜 | ここから上を全部（n 波以上） |', '|---|---|---|---|---|---|']
def h1n(e):
    o = ((e.get('lab') or {}).get('H1') or {}).get('own'); return None if not o else o['n']
X = [(h1n(e), e) for e in L4 if h1n(e) is not None]
for n in range(1, 13):
    L = [e for k, e in X if (k == n if n < 12 else k >= 12)]; U = [e for k, e in X if k >= n]
    if L: out.append(f"| {n if n < 12 else '12 以上'}波（{'推進' if n % 2 else '押し'}） | {len(L)} | {f(L)} | {f([e for e in L if yr(e['te']) <= 2014])} | {f([e for e in L if yr(e['te']) > 2014])} | {len(U)} 件・{f(U)} |")
out += ['', '## クロスから何回目の押しか（H1 の 20 が 75 の入りの側の時）', '', '| 押し | 入り | 2R | 前半〜2014 | 後半 2015〜 | ここから上を全部（n 回目以上） |', '|---|---|---|---|---|---|']
Y = []
for e in L4:
    q = MA.get((e['_s'], f"{e['te']},{e['v']}"))
    if q and q['x'] and q.get('pba') is not None: Y.append((q['pba'], e))
for n in range(1, 13):
    L = [e for k, e in Y if (k == n if n < 12 else k >= 12)]; U = [e for k, e in Y if k >= n]
    if L: out.append(f"| {n if n < 12 else '12 以上'} 回目 | {len(L)} | {f(L)} | {f([e for e in L if yr(e['te']) <= 2014])} | {f([e for e in L if yr(e['te']) > 2014])} | {len(U)} 件・{f(U)} |")
open('results/rep4w2_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
