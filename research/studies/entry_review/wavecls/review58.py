# 12/31 review58: あなた「（MA がクロスしている間は数え直さない）確定じゃないけど、一回数え直してデータがどう変わるか見たい。1 時間足だけで」
#  → results/eu21c/review58.md（読むだけ）。新しい H1 の数え＝wavecls/h1hold.py（vcore の MAH=H1）。枝（押し 2 回目以上）、カット 1・2 の後、A2。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review57.py').read().split("o = ['# 枝の H1 の波の数")[0]
exec(src)
DIR = {'ユーロドル': 'eu21c', 'EURUSD': 'eu21c', 'AUDUSD': 'au21c', 'EURJPY': 'ej21', 'USDJPY': 'uj21', 'CADJPY': 'cj21', 'USDCAD': 'uc21', 'AUDJPY': 'aj21', 'GBPUSD': 'gu21', 'GBPJPY': 'gj21', 'USDCHF': 'uf21', 'CHFJPY': 'cf21'}
HH = {d: json.load(open(f'{ER}/results/{d}/h1hold.json')) for d in set(DIR.values())}
def n2(e):
    x = HH[DIR[e['_s']]].get(f"{e['te']},{e['v']}"); return ((x or {}).get('own') or {}).get('n') if x else 'なし'
nm = lambda k: '数えなし' if k is None else '（付けていない）' if k == 'なし' else f'{k} 波' if k <= 10 else '11 波以上'
o = ['# H1 の新しい数え（MA がクロスしている間は、その向きに数え直さない）', '', '新しい数え：H1 の 20・75 SMA が入りの向きにクロスしている間は、ダウの押し安値を割っても、H4 が押しの波を付けても、その向きの H1 の数えを 1 からやり直さない（深い押しとして数え続ける）。逆のクロスになったら、今までと同じ数えに戻す。起点（前の安値）を越えた時は今まで通り数え直す。', '入りの時点で分かっていた点だけで数えている。枝（押し 2 回目以上）、カット 1・2 の後、A2。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    ch = sum(n1(e) != n2(e) for e in M)
    o += [f'## {lab}（{len(M)} 件、数えが変わった {ch} 件）', '', '### 今の数え → 新しい数え（件数）', '']
    K = sorted({n1(e) for e in M} | {n2(e) for e in M}, key=lambda k: (k is None or k == 'なし', 99 if k in (None, 'なし') else min(k, 11)))
    rows = sorted({min(n1(e), 11) if n1(e) else n1(e) for e in M}, key=lambda k: (k is None, k or 0)); cols = sorted({min(n2(e), 11) if isinstance(n2(e), int) else n2(e) for e in M}, key=lambda k: (not isinstance(k, int), k if isinstance(k, int) else 0))
    cl = lambda k: min(k, 11) if isinstance(k, int) else k
    o += ['| 今 ＼ 新しい | ' + ' | '.join(nm(c) for c in cols) + ' |', '|---' * (len(cols) + 1) + '|']
    for r in rows: o.append(f'| {nm(r)} | ' + ' | '.join(str(sum(cl(n1(e)) == r and cl(n2(e)) == c for e in M) or '') for c in cols) + ' |')
    o += ['', '### 新しい数えの 1 つずつ（左は今の数えで同じ数の入り）', '', '| H1 の波 | 今の数え：件数・2R・1 件・PF | 新しい数え：件数・2R | 合計 R | 1 件 | 前半・後半 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
    for c in cols:
        g = [e for e in M if cl(n2(e)) == c]; g0 = [e for e in M if cl(n1(e)) == c]; s = st(g); s0 = st(g0)
        a = [e['r2'] for e in g if e['r2'] is not None and e['yr'] <= 2014]; b = [e['r2'] for e in g if e['r2'] is not None and e['yr'] > 2014]
        left = f"{len(g0)}・{p2(g0):.0f}%・{s0[2]:+.2f}・{s0[4]:.2f}" if s0 else f"{len(g0)}"
        o.append(f"| {nm(c)} | {left} | {len(g)}・{p2(g):.0f}% | " + (f"{s[1]:+.0f}R | {s[2]:+.2f} | {np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else '— | — | — | — | — |'))
    o += ['', '### 今の 4 波の入りは、新しい数えで何になったか', '', '| 新しい数え | 件数 | 2R | 1 件 |', '|---|---|---|---|']
    for c in cols:
        g = [e for e in M if n1(e) == 4 and cl(n2(e)) == c]
        if g: x = [e['r2'] for e in g if e['r2'] is not None]; o.append(f"| {nm(c)} | {len(g)} | {p2(g):.0f}% | {np.mean(x):+.2f} |" if x else f"| {nm(c)} | {len(g)} | {p2(g):.0f}% | — |")
    o += ['', '### 切り方（残った入りの成績）', '', '| 切り方 | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|']
    for t, c in (('切らない', lambda e: True), ('今の数えの 4 波を切る', lambda e: n1(e) != 4), ('新しい数えの 4 波を切る', lambda e: n2(e) != 4)):
        g = [e for e in M if c(e)]; s = st(g); o.append(f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |")
    o.append('')
open(f'{ER}/results/eu21c/review58.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
