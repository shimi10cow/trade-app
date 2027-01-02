"""1/2 あなた「裁量では点数で入っている：推進 TL（日足か H4）＋2、水平線＋1、MA（H1 の 20 と 75 のクロス後、75 の傾きが入りの向き）＋1、調整 TL（割れた）＋1。H1 の TL では入らない。
4 点以上で入る感じ。全部そろわなくてよい。どれぐらい組み合わせればエッジが見えるか」: 土台（4,981 件、重なりの根拠は全部合わせた）を点数で分ける。
MA＝h1ma の ok（20 が 75 の入りの側、75 が 5 本前より入りの向き）。調整 TL＝l3 の割れた（H1 の調整 TL、新しい引き方）。H1 の TL は 0 点（下に「H1 の TL を 1 点にした時」も）。読むだけ。"""
import json, runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, s3, r, yr, n, ev = G['B'], G['s3'], G['r'], G['yr'], G['n'], G['ev']
g = G
while 'P' not in g: g = g['G']
MA = {}
for s, w, c, ho in g['P']:
    for k, q in json.load(open(f'results/{w}/h1ma.json')).items(): MA[(s, k)] = q
U = collections.defaultdict(set)
for e in s3: U[(e['_s'], e['te'], e['v'])].update(e['kinds'])
ka = lambda e: U[(e['_s'], e['te'], e['v'])]
def parts(e, h1tl=0):
    k = ka(e)
    tl = 2 if ('推進TL D1' in k or '推進TL H4' in k) else 0
    hz = 1 if any(not x.startswith('推進TL') for x in k) else 0
    ma = 1 if (MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}).get('ok') else 0
    ct = 1 if (e.get('l3') or {}).get('brok') else 0
    h1 = h1tl if '推進TL H1' in k else 0
    return tl, hz, ma, ct, h1
sc = lambda e, h1tl=0: sum(parts(e, h1tl))
BOX = [('全体', lambda e: True), ('H1 の 1〜3 波', lambda e: n(e) in (1, 2, 3)), ('H1 の 4 波以降', lambda e: n(e) is not None and n(e) >= 4)]
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件・{round(r(L))}%）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    f = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{f(h)}・後{f(k)}"
out = ['# 土台：裁量の点数（11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。点数＝推進 TL（日足・H4）2＋水平線 1＋MA 1＋調整 TL 割れ 1（最大 5）。', '']
for h1tl, t in ((0, 'H1 の TL は 0 点'), (1, 'H1 の TL を 1 点にした時（最大 6）')):
    out += [f'## 点数ごと（{t}）', '', '| 点数 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
    for p in range(0, 7 if h1tl else 6):
        L = [e for e in B if sc(e, h1tl) == p]
        if L: out.append(f'| {p} 点 | ' + ' | '.join(cell([e for e in L if bf(e)]) for _, bf in BOX) + ' |')
    out += ['', f'## この点数以上（{t}）', '', '| 点数 | ' + ' | '.join(b for b, _ in BOX) + ' |', '|---' * 4 + '|']
    for p in range(1, 7 if h1tl else 6):
        L = [e for e in B if sc(e, h1tl) >= p]
        if L: out.append(f'| {p} 点以上 | ' + ' | '.join(cell([e for e in L if bf(e)]) for _, bf in BOX) + ' |')
    out.append('')
out += ['## 組み合わせごと（H1 の TL は 0 点、推進 TL・水平線・MA・調整 TL の有る無し）', '', '| 推進 TL | 水平線 | MA | 調整 TL 割れ | 点数 | 全体 |', '|---|---|---|---|---|---|']
C = collections.defaultdict(list)
for e in B: C[parts(e)[:4]].append(e)
for k in sorted(C, key=lambda k: (-sum(k), k)):
    out.append(f"| {'○' if k[0] else '−'} | {'○' if k[1] else '−'} | {'○' if k[2] else '−'} | {'○' if k[3] else '−'} | {sum(k)} | {cell(C[k])} |")
open('results/rep4score_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
