# 12/29 あなた「俺は TL だけで入ることはない。水平線がベースにあって入る。TL のみは外す候補に入れていい。その前提で考えて」
#  1 段目を通った入り（keep1、入り足ごとに 1 件）を、触れた線（hk）で TL だけ／水平線だけ／両方 に分け、TL だけは近くの水平線（line・gnear）があるかでも分ける。読むだけ。
import json, collections
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
TL = lambda s: s.startswith('推進TL')
def kind(e):
    ks = e['hk'].split('・'); t = [k for k in ks if TL(k)]; h = [k for k in ks if not TL(k)]
    if t and not h: return 'TL だけ（' + '・'.join(sorted(set(k.split()[-1] for k in t))) + '）'
    return '両方' if t else '水平線だけ'
def near(e):   # TL だけの入りで、地の確かめ（line）か近くの水平線（gnear）に水平線が出ているか
    ks = [k for k in e['line'].split('・') if not TL(k)]
    return '近くに水平線あり' if ks or (e.get('gnear') and not TL(e['gnear'])) else '水平線なし'
h4 = lambda e: (lambda s: bool(s) and s['ph'] == '推進' and s['n'] == 3)((e['lab'].get('H4') or {}).get('own'))
pb = lambda e: 'クロス前' if not e['ma'].get('x') else ('1回目まで' if (e['ma'].get('pba') or 0) <= 1 else '2回目' if e['ma']['pba'] == 2 else '3回目以上')
out = [f'# 根拠の線の種類（1 段目を通った入り {len(E)} 件、入り足ごとに 1 件）', '', 'セル：2R（件数）1 回あたり 偶数年・奇数年。', '',
       '| 触れた線 | 全体 | H4 3波の中 | それ以外 |', '|---|---|---|---|']
for k in sorted({kind(e) for e in E}):
    g = [e for e in E if kind(e) == k]; out.append(f'| {k} | {cell(g)} | {cell([e for e in g if h4(e)])} | {cell([e for e in g if not h4(e)])} |')
T = [e for e in E if kind(e).startswith('TL')]; N = [e for e in E if not kind(e).startswith('TL')]
out += [f'| **TL だけ（合計）** | {cell(T)} | {cell([e for e in T if h4(e)])} | {cell([e for e in T if not h4(e)])} |',
        f'| **水平線が入っている（水平線だけ＋両方）** | {cell(N)} | {cell([e for e in N if h4(e)])} | {cell([e for e in N if not h4(e)])} |', '',
        '## TL だけの入り：近くに水平線があるか', '', '| | 全体 | H4 3波の中 | それ以外 |', '|---|---|---|---|']
for k in ('近くに水平線あり', '水平線なし'):
    g = [e for e in T if near(e) == k]; out.append(f'| {k} | {cell(g)} | {cell([e for e in g if h4(e)])} | {cell([e for e in g if not h4(e)])} |')
out += ['', '## 線の種類 × H1 の押しの回数', '', '| | クロス前 | 1回目まで | 2回目 | 3回目以上 |', '|---|---|---|---|---|']
for nm, G in (('TL だけ', T), ('水平線が入っている', N), ('TL だけ・H4 3波の中', [e for e in T if h4(e)]), ('水平線が入っている・H4 3波の中', [e for e in N if h4(e)])):
    out.append(f'| {nm} | ' + ' | '.join(cell([e for e in G if pb(e) == p]) for p in ('クロス前', '1回目まで', '2回目', '3回目以上')) + ' |')
X = [e for e in E if h4(e) and pb(e) == '3回目以上']
out += ['', f'## H4 3波 × 押し 3回目以上（{len(X)} 件）を線で分ける', '', '| | 件数・2R |', '|---|---|']
for k in sorted({kind(e) for e in X}): out.append(f'| {k} | {cell([e for e in X if kind(e) == k])} |')
for k in ('出入口', '砦', '2回止まった', 'ダブルボトムのネック', '前の高値'):
    g = [e for e in X if k in e['hk']]; out.append(f'| 水平線「{k}」に触れた | {cell(g)} |')
open(f'{R}/tlonly.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
H1T = [e for e in E if kind(e) == 'TL だけ（H1）']
add = ['', '## TL だけ（H1）の中を分ける', '', '| | 2R |', '|---|---|']
for p in ('クロス前', '1回目まで', '2回目', '3回目以上'): add.append(f'| H1 押し {p} | {cell([e for e in H1T if pb(e) == p])} |')
add.append(f"| H4 3波の中 | {cell([e for e in H1T if h4(e)])} |")
add += ['', '## 外した後（候補ごと）', '', '| 外すもの | 外す件数・2R | 残り |', '|---|---|---|']
C = {'TL だけ（H1）全部': lambda e: kind(e) == 'TL だけ（H1）',
     'TL だけ（H1・H4・両方の H1）': lambda e: kind(e) in ('TL だけ（H1）', 'TL だけ（H1・H4）'),
     'TL だけ（H1）× クロス後': lambda e: kind(e) == 'TL だけ（H1）' and e['ma'].get('x'),
     'H4 3波 × 押し 3回目以上（線を問わず）': lambda e: h4(e) and pb(e) == '3回目以上',
     'TL だけ（H1）全部 ＋ H4 3波 × 押し 3回目以上': lambda e: kind(e) == 'TL だけ（H1）' or (h4(e) and pb(e) == '3回目以上')}
for k, f in C.items():
    a = [e for e in E if f(e)]; b = [e for e in E if not f(e)]; add.append(f'| {k} | {cell(a)} | {cell(b)} |')
open(f'{R}/tlonly.md', 'a').write('\n'.join(add) + '\n'); print('\n'.join(add))
