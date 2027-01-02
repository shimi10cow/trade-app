"""1/2 あなた「ちょっとずつ削るのは無理。いい所をスパッと取る。H1 の波の数と根拠（水平線・TL・両方）、調整 TL が割れているか、H1 の 75 の傾き。根拠別・波別に分けると傾向が見えるはず」:
土台（H4 押し 4 波の EA、重なり 1 件、4,981 件）を H1 の波 × 根拠 で分け、その中を調整 TL（l3：なし・割れた・まだ）と H1 の 75 の傾き（h1ma sl：5 本前より入りの向きに上がっている）で分ける。
スプ込み 2R、1 回あたり R、前半〜2014 / 後半 2015〜。読むだけ。"""
import json, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4base.py')
B, r, yr, n, ev, P = G['B'], G['r'], G['yr'], G['n'], G['ev'], None
g=G
while 'P' not in g: g=g['G']
P=g['P']
MA = {}
for s, w, c, ho in P:
    for k, q in json.load(open(f'results/{w}/h1ma.json')).items(): MA[(s, k)] = q
ma = lambda e: MA.get((e['_s'], f"{e['te']},{e['v']}")) or {}
def gk(e):
    K = set('TL' if k.startswith(('推進TL', '調整TL')) else '水平線' for k in e.get('kinds') or [])
    return '両方' if len(K) == 2 else ('水平線だけ' if K == {'水平線'} else 'TL だけ')
def l3(e):
    l = e.get('l3') or {}
    return '調整 TL なし' if not l.get('has') else ('調整 TL 割れた' if l.get('brok') else '調整 TL まだ割れていない')
s75 = lambda e: None if ma(e).get('sl') is None else ('75 が入りの向きに傾いている' if ma(e)['sl'] >= 0 else '75 が逆に傾いている')
def cell(L):
    if len(L) < 30: return f"（{len(L)} 件）" if L else '—'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    q = lambda X: f"{round(r(X))}" if len(X) >= 30 else '—'
    return f"{round(r(L))}%・{ev(L):+.2f}R（{len(L)}）前{q(h)}・後{q(k)}"
W = [1, 2, 3, 4, 6]; GB = ['水平線だけ', 'TL だけ', '両方']
out = ['# 土台から、いい所を取る：H1 の波 × 根拠 × 調整 TL・75 の傾き（11 通貨、1/2）', '', f'土台 {len(B)} 件・{r(B):.1f}%・{ev(B):+.2f}R。セル＝2R・1 回あたり（件数）前半 / 後半。30 件未満は件数だけ。', '',
       '## H1 の波 × 根拠', '', '| H1 の波 | ' + ' | '.join(GB) + ' |', '|---' * 4 + '|']
for w in W: out.append(f"| {w} 波 | " + ' | '.join(cell([e for e in B if n(e) == w and gk(e) == b]) for b in GB) + ' |')
good = []
for w in W:
    out += ['', f'## H1 の {w} 波（{"推進" if w % 2 else "押し"}）の中', '', '| 分け | ' + ' | '.join(GB) + ' |', '|---' * 4 + '|']
    for t, g in [(x, (lambda x: lambda e: l3(e) == x)(x)) for x in ('調整 TL なし', '調整 TL 割れた', '調整 TL まだ割れていない')] + [(x, (lambda x: lambda e: s75(e) == x)(x)) for x in ('75 が入りの向きに傾いている', '75 が逆に傾いている')]:
        cs = []
        for b in GB:
            L = [e for e in B if n(e) == w and gk(e) == b and g(e)]; cs.append(cell(L))
            h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
            if len(L) >= 100 and len(h) >= 30 and len(k) >= 30 and r(h) >= 36 and r(k) >= 36: good.append((r(L), f"H1 {w} 波・{b}・{t}", L))
        out.append(f'| {t} | ' + ' | '.join(cs) + ' |')
out += ['', '## 前半も後半も 36% 以上で 100 件以上のセル', '', '| セル | 2R・1 回あたり（件数）前半 / 後半 |', '|---|---|']
for _, t, L in sorted(good, key=lambda x: -x[0]): out.append(f'| {t} | {cell(L)} |')
open('results/rep4pick_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
