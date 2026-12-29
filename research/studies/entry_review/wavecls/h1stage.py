# 12/29 H1 の状態の区分表（あなた「MA で切る方がきれい。クロスからの時間、トレンドの過熱は見るべき」「H4 3波のくくりは仕方ない、これでやる」）
#  対象：1 段目を通った入り（keep1、入り足ごとに 1 件）。全体と H4 3波の中の両方。読むだけ（回し直しなし）。
import json, collections, numpy as np
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); H = json.load(open(f'{R}/h1state.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
for e in E: e['hs'] = H.get(f"{e['te']},{e['v']}", {})
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
h4 = lambda e: (lambda s: bool(s) and s['ph'] == '推進' and s['n'] == 3)((e['lab'].get('H4') or {}).get('own'))
X = lambda e: bool(e['ma'].get('x'))
def pb(e):
    n = e['ma'].get('pba')
    return '—' if n is None else 'クロス前' if not X(e) else ['1回目まで', '1回目まで', '2回目', '3回目'][n] if n <= 3 else '4回目以上'
def q3(key):
    v = [e['hs'].get(key) for e in E if X(e) and e['hs'].get(key) is not None]; return np.percentile(v, [33.3, 66.7])
CUT = {k: q3(k) for k in ('hx', 'run', 'gap')}
def tri(e, k, labs):
    x = e['hs'].get(k)
    if not X(e) or x is None: return 'クロス前'
    a, b = CUT[k]; return labs[0] if x < a else labs[1] if x < b else labs[2]
def stage(e):   # 区分案：押しの回数 × 時間 × 過熱（走り）を 4 つに
    if not X(e): return '0 クロス前'
    n = e['ma'].get('pba') or 0; hx = e['hs'].get('hx', 0); run = e['hs'].get('run', 0)
    if n <= 1 and hx < CUT['hx'][0]: return '1 クロス直後'
    if run >= CUT['run'][1] or n >= 4: return '4 過熱・進みすぎ'
    if n <= 2 and hx < CUT['hx'][1]: return '2 走り始め'
    return '3 進んだ'
ROWS = [('押しの回数', pb, None),
        ('クロスからの時間', lambda e: tri(e, 'hx', ('短い', '中', '長い')), 'hx'),
        ('クロスからの走り', lambda e: tri(e, 'run', ('小さい', '中', '大きい')), 'run'),
        ('20 と 75 の開き', lambda e: tri(e, 'gap', ('狭い', '中', '広い')), 'gap'),
        ('区分（案）', stage, None)]
out = [f'# H1 の状態の区分表（1 段目を通った入り {len(E)} 件、入り足ごとに 1 件）', '',
       'セル：2R に届いた割合（件数）1 回あたり（2R 届く=+2、届かない=-1 とした平均） 偶数年・奇数年の 2R 割合。', '',
       f"全体：{cell(E)}　H4 3波の中：{cell([e for e in E if h4(e)])}　それ以外：{cell([e for e in E if not h4(e)])}", '',
       '3 段の境目（クロス後の入りの 3 等分）：' + '、'.join(f"{n} {CUT[k][0]:.1f}・{CUT[k][1]:.1f}" for n, k in (('時間(時間)', 'hx'), ('走り(ATR)', 'run'), ('開き(ATR)', 'gap'))), '']
for name, f, _ in ROWS:
    out += [f'## {name}', '', '| | 全体 | H4 3波の中 | それ以外 |', '|---|---|---|---|']
    for k in sorted({f(e) for e in E}, key=lambda s: (s != 'クロス前', s)):
        g = [e for e in E if f(e) == k]; out.append(f"| {k} | {cell(g)} | {cell([e for e in g if h4(e)])} | {cell([e for e in g if not h4(e)])} |")
    out.append('')
out += ['## 押しの回数 × 時間（クロス後だけ）', '', '| 押し＼時間 | 短い | 中 | 長い |', '|---|---|---|---|']
for p in ('1回目まで', '2回目', '3回目', '4回目以上'):
    out.append(f'| {p} | ' + ' | '.join(cell([e for e in E if pb(e) == p and tri(e, 'hx', ('短い', '中', '長い')) == t]) for t in ('短い', '中', '長い')) + ' |')
out += ['', '## 押しの回数 × 走り（クロス後だけ）', '', '| 押し＼走り | 小さい | 中 | 大きい |', '|---|---|---|---|']
for p in ('1回目まで', '2回目', '3回目', '4回目以上'):
    out.append(f'| {p} | ' + ' | '.join(cell([e for e in E if pb(e) == p and tri(e, 'run', ('小さい', '中', '大きい')) == t]) for t in ('小さい', '中', '大きい')) + ' |')
open(f'{R}/h1stage.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
