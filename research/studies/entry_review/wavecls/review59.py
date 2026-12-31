# 12/31 review59: あなた「案 1 で数え直す」（MA がクロスしている間は数え直さない、ただし H4 の押しの波が決まったら H1 は数え直す）→ results/eu21c/review59.md（読むだけ）。
#  3 つの数えを比べる：今・新しい（review58、h1hold.json）・案 1（h1hold2.json）。枝（押し 2 回目以上）、カット 1・2 の後、A2。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review58.py').read().split("o = ['# H1 の新しい数え")[0]
exec(src)
H2 = {d: json.load(open(f'{ER}/results/{d}/h1hold2.json')) for d in set(DIR.values()) if d != 'au21c'}
def n3(e):
    x = H2[DIR[e['_s']]].get(f"{e['te']},{e['v']}"); return ((x or {}).get('own') or {}).get('n') if x else 'なし'
cl = lambda k: min(k, 11) if isinstance(k, int) else k
CN = [('今の数え', n1), ('新しい数え', n2), ('案 1', n3)]
o = ['# H1 の数え 3 つを比べる（今・新しい・案 1）', '', '新しい数え：H1 の 20・75 がクロスしている間は、その向きに数え直さない。案 1：それに加えて、H4 の押しの波（偶数）が決まったら H1 は数え直す（前の決まりを戻す）。', '枝（押し 2 回目以上）、カット 1・2 の後、A2。各欄：件数・2R・1 件 R・PF。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    o += [f'## {lab}（{len(M)} 件。今と違う：新しい {sum(n1(e) != n2(e) for e in M)} 件・案 1 {sum(n1(e) != n3(e) for e in M)} 件）', '', '| H1 の波 | ' + ' | '.join(c for c, _ in CN) + ' |', '|---|---|---|---|']
    ks = sorted({cl(fn(e)) for _, fn in CN for e in M}, key=lambda k: (not isinstance(k, int), k if isinstance(k, int) else 0))
    for k in ks:
        cells = []
        for _, fn in CN:
            g = [e for e in M if cl(fn(e)) == k]; s = st(g)
            cells.append(f"{len(g)}・{p2(g):.0f}%・{s[2]:+.2f}・{s[4]:.2f}" if s else (str(len(g)) if g else '—'))
        o.append(f"| {nm(k)} | " + ' | '.join(cells) + ' |')
    o += ['', '| 4 波を切る | 件数 | 2R | 合計 R | 1 件 | 前半・後半 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
    for t, c in [('切らない', lambda e: True)] + [(f'{c}の 4 波を切る', lambda e, fn=fn: fn(e) != 4) for c, fn in CN]:
        g = [e for e in M if c(e)]; s = st(g); a = [e['r2'] for e in g if e['r2'] is not None and e['yr'] <= 2014]; b = [e['r2'] for e in g if e['r2'] is not None and e['yr'] > 2014]
        o.append(f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {np.mean(a):+.2f}・{np.mean(b):+.2f} | {s[3]:.0f}R | {s[4]:.2f} |")
    o += ['', '| 今の数え ＼ 案 1（件数） | ' + ' | '.join(nm(k) for k in ks) + ' |', '|---' * (len(ks) + 1) + '|']
    for r in ks:
        row = [str(sum(cl(n1(e)) == r and cl(n3(e)) == k for e in M) or '') for k in ks]
        if any(row): o.append(f'| {nm(r)} | ' + ' | '.join(row) + ' |')
    o.append('')
open(f'{ER}/results/eu21c/review59.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
