# 12/29 the 20-year runs: 3 M15 swing sizes (0.5 ATR4 / 1.9 / 2.2 ATR7) x 2 bottoms (今 = lowest of the 24 h, イメージ = the latest low, TRIGBOT=2), the new rules,
#  kept years out. Cells: 2R（件数）1 回あたりの R, and 偶/奇 = 2R in even / odd years. → results/w20_tables.md
import json, datetime, collections, os
RUNS = [('0.5・今', 'w20_z05'), ('0.5・イメージ', 'w20_z05i'), ('1.9・今', 'w20_z19'), ('1.9・イメージ', 'w20_z19i'), ('2.2・今', 'w20_z22'), ('2.2・イメージ', 'w20_z22i')] + ([('使い分け', os.environ['SW'])] if os.environ.get('SW') else [])
D = {}
for n, w in RUNS:
    E = json.load(open(f'results/{w}/wide.json')); F = json.load(open(f'results/{w}/feat.json'))
    LB = {(x['te'], x['v']): x for x in json.load(open(f'results/{w}/labels.json'))}; MA = json.load(open(f'results/{w}/h1ma.json'))
    for e in E: e['f'] = F.get(f"{e['t0']},{e['v']}", {}); e['lb'] = LB.get((e['te'], e['v'])); e['ma'] = MA.get(f"{e['te']},{e['v']}", {})
    D[n] = E
yr = lambda e: datetime.datetime.fromtimestamp(e['te'] * 60, datetime.UTC).year
def r2(g): return sum(x['mfe'] >= 2 for x in g) / len(g) if g else None
def cell(g, eo=True):
    if not g: return '—'
    p = r2(g); s = f"{round(100 * p)}%（{len(g)}）{3 * p - 1:+.2f}"
    if eo:
        a, b = [x for x in g if yr(x) % 2 == 0], [x for x in g if yr(x) % 2]
        s += f" 偶{round(100 * r2(a)) if a else '—'}・奇{round(100 * r2(b)) if b else '—'}"
    return s
def bins(x, cuts, labs):
    if x is None: return '—'
    for c, l in zip(cuts, labs):
        if x < c: return l
    return labs[-1]
kind = lambda e: 'ダブル' if 'ダブル' in e['trig'] else 'ダウ転換'
ltype = lambda e: 'TL' if any('TL' in z for z in e['line'].split('・')) else '水平線'
def wv(tf):
    def f(e):
        s = e['lb'] and e['lb']['lab'].get(tf, {}).get('own'); return '数えなし' if not s else f"{s['ph']} {s['n'] if s['n'] <= 5 else '6 以上'}"
    return f
CUTS = [('形', kind), ('線の種類', ltype), ('根拠', None),
        ('直前 24 時間に線を割っていたか（ATR4、+ ＝線の向こうまで行っていた）', lambda e: bins(e['f'].get('pre24'), (-0.3, 0.3, 1), ('線から 0.3 超え離れていた', '線の近く（±0.3）', '0.3〜1 割っていた', '1 超え割っていた'))),
        ('触れてから入るまでに線を割った深さ（ATR4）', lambda e: bins(e['f'].get('brk'), (0, 0.3, 0.6), ('割らない', '0〜0.3', '0.3〜0.6', '0.6 以上'))),
        ('出入口・ネックの大きさ（底から ATR4）', lambda e: bins(e['f'].get('pr'), (0.8, 1.2, 2), ('0.5〜0.8', '0.8〜1.2', '1.2〜2', '2 以上'))),
        ('直前 2 時間の一番速い動き（ATR4）', lambda e: bins(e['f'].get('fast2'), (1, 2, 3), ('1 未満', '1〜2', '2〜3', '3 以上'))),
        ('触れる前 12 時間のまっすぐ度', lambda e: bins(e['f'].get('er12'), (0.1, 0.3, 0.5), ('0.1 未満（うだうだ）', '0.1〜0.3', '0.3〜0.5', '0.5 以上（まっすぐ）'))),
        ('触れる前 12 時間の M15 のダウの点の数', lambda e: bins(e['f'].get('pts_in'), (3, 5, 8), ('0〜2', '3〜4', '5〜7', '8 以上'))),
        ('触れてから入るまでの M15 のダウの点の数', lambda e: bins(e['f'].get('pts_out'), (1, 2, 4), ('0', '1', '2〜3', '4 以上'))),
        ('触れてから入るまで', lambda e: bins(e['f'].get('tw'), (1, 4, 12), ('1 時間未満', '1〜4 時間', '4〜12 時間', '12 時間以上'))),
        ('損切り幅（ATR4）', lambda e: bins(e['Ra4'], (0.8, 1.3, 2), ('0.8 未満', '0.8〜1.3', '1.3〜2', '2 以上'))),
        ('H1 の 20・75', lambda e: '—' if not e['ma'] else 'クロス済み・75 が向きに傾く' if e['ma'].get('ok') else 'クロス済み・75 は逆か平ら' if e['ma'].get('x') else 'クロス前'),
        ('H1 の押しの回数（クロス後）', lambda e: '—' if not e['ma'].get('pba') else bins(e['ma']['pba'], (2, 3, 4), ('1 回目', '2 回目', '3 回目', '4 回目以上'))),
        ('波（W1、自分の向き）', wv('W1')), ('波（D1、自分の向き）', wv('D1')), ('波（H4、自分の向き）', wv('H4')), ('波（H1、自分の向き）', wv('H1'))]
def grp(E, f): 
    G = collections.defaultdict(list)
    for e in E:
        for k in (e['line'].split('・') if f is None else [f(e)]): G[k].append(e)
    return G
L = ['# 20 年：M15 の幅 3 つ × 底の取り方 2 つ（新しい決まり、取ってある年を除く）', '', 'セル：2R（件数）1 回あたりの R、偶・奇＝偶数年・奇数年の 2R。1 回あたり＝2R で利確・1R で損切りとした時（2R 率 × 3 − 1）。今＝24 時間で一番安い安値を底、イメージ＝一番新しい安値を底。', '',
     '## 全体', '', '| | 2R（件数）1 回あたり 偶・奇 |', '|---|---|'] + [f'| {n} | {cell(D[n])} |' for n, _ in RUNS]
# 今 first, イメージ when 今 has no entry on that touch
for s in ('0.5', '1.9', '2.2'):
    A = {(e['v'], e['t0']): e for e in D[f'{s}・今']}; B = {(e['v'], e['t0']): e for e in D[f'{s}・イメージ']}
    M = list(A.values()) + [e for k, e in B.items() if k not in A]; L.append(f'| {s}・今で入れない時だけイメージ | {cell(M)} |')
for t, f in CUTS:
    G = {n: grp(D[n], f) for n, _ in RUNS}; ks = sorted(set().union(*G.values()), key=lambda k: -len(G['1.9・今'].get(k, [])))
    L += ['', f'## {t}', '', '| | ' + ' | '.join(n for n, _ in RUNS) + ' |', '|---' * (len(RUNS) + 1) + '|'] + [f'| {k} | ' + ' | '.join(cell(G[n].get(k, []), False) for n, _ in RUNS) + ' |' for k in ks]
# 今 vs イメージ on the touches where they differ
L += ['', '## 今とイメージで入りが違う触れだけ（同じ触れで、今の入り と イメージの入り）', '']
for s in ('0.5', '1.9', '2.2'):
    A = {(e['v'], e['t0']): e for e in D[f'{s}・今']}; B = {(e['v'], e['t0']): e for e in D[f'{s}・イメージ']}
    dk = [k for k in set(A) | set(B) if not (k in A and k in B and A[k]['te'] == B[k]['te'])]
    a = [A[k] for k in dk if k in A]; b = [B[k] for k in dk if k in B]
    L += [f'### {s}（違う触れ {len(dk)}：今だけ入る {sum(k in A and k not in B for k in dk)}・イメージだけ入る {sum(k in B and k not in A for k in dk)}・両方入るが足が違う {sum(k in A and k in B for k in dk)}）', '', f'全体：今 {cell(a)}／イメージ {cell(b)}', '', '| 条件 | 今 | イメージ |', '|---|---|---|']
    for t, f in CUTS[:12]:
        if f is None: continue
        ga, gb = grp(a, f), grp(b, f)
        for k in sorted(set(ga) | set(gb), key=lambda k: -len(gb.get(k, []))): L.append(f'| {t[:14]}：{k} | {cell(ga.get(k, []))} | {cell(gb.get(k, []))} |')
    L.append('')
open(os.environ.get('OUT', 'results/w20_tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:20]))
