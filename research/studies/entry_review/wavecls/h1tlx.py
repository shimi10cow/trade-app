# 12/29 あなた「H1 の TL 全部外すのは外しすぎ。H1 の TL かつ何か、がいい気がする」→ TL だけ（H1）547 件の中を、記録済みの項目 1 つずつで分ける。読むだけ。
import json, numpy as np
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}; H = json.load(open(f'{R}/h1state.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
for e in E: e['hs'] = H.get(f"{e['te']},{e['v']}", {})
TLk = lambda s: s.startswith('推進TL')
T = [e for e in E if all(TLk(k) for k in e['hk'].split('・')) and {k.split()[-1] for k in e['hk'].split('・')} == {'H1'}]
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
wv = lambda tf: lambda e: (lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 4 else '5波以上')((e['lab'].get(tf) or {}).get('own'))
pb = lambda e: 'クロス前' if not e['ma'].get('x') else ('1回目まで' if (e['ma'].get('pba') or 0) <= 1 else '2回目' if e['ma']['pba'] == 2 else '3回目以上')
def q(key, src, labs):
    v = sorted(x for x in (src(e).get(key) for e in T) if x is not None); c = np.percentile(v, [33.3, 66.7])
    return lambda e: (lambda x: '—' if x is None else labs[0] if x < c[0] else labs[1] if x < c[1] else labs[2])(src(e).get(key))
F = {'H1 の押しの回数': pb, 'H4 の波': wv('H4'), '日足の波': wv('D1'), '週足の波': wv('W1'),
     'H1 の MA の位置': lambda e: e['ma'].get('pos') or '—',
     'クロスからの時間': q('hx', lambda e: e['hs'], ('短い', '中', '長い')),
     'クロスからの走り': q('run', lambda e: e['hs'], ('小さい', '中', '大きい')),
     '20 と 75 の開き': q('gap', lambda e: e['hs'], ('狭い', '中', '広い')),
     '線を割った深さ（brk）': q('brk', lambda e: e['f'], ('浅い', '中', '深い')),
     '入り方': lambda e: e['trig'], 'TL の触れ方（何回目）': lambda e: str(e['ma'].get('nb')) if False else '—'}
F.pop('TL の触れ方（何回目）')
out = [f'# TL だけ（H1）の入り {len(T)} 件を 1 つずつ分ける', '', f'全体：{cell(T)}', '']
for name, f in F.items():
    out += [f'## {name}', '', '| | 2R（件数）1回あたり 偶・奇 |', '|---|---|']
    for k in sorted({f(e) for e in T}): out.append(f'| {k} | {cell([e for e in T if f(e) == k])} |')
    out.append('')
open(f'{R}/h1tlx.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
gw = F['20 と 75 の開き']; h4 = F['H4 の波']; d1 = F['日足の波']
h4x = lambda e: h4(e) == '3波' and pb(e) == '3回目以上'
C = {'A：H4 3波': lambda e: h4(e) == '3波', 'B：日足 5波以上': lambda e: d1(e) == '5波以上', 'C：20 と 75 の開きが広い（過熱）': lambda e: gw(e) == '広い',
     'D：MA の間': lambda e: e['ma'].get('pos') == '間', 'A か B': lambda e: h4(e) == '3波' or d1(e) == '5波以上',
     'A か B か C': lambda e: h4(e) == '3波' or d1(e) == '5波以上' or gw(e) == '広い'}
Ts = set(map(id, T)); add = ['## TL だけ（H1）かつ○○ を外した時', '', '（どの形でも、H4 3波 × 押し 3回目以上 は線を問わず一緒に外す）', '', '| TL だけ（H1）かつ | 外す件数（2R） | 残り |', '|---|---|---|']
base = [e for e in E if not h4x(e)]; add.append(f'| （H1 の TL は外さない） | {cell([e for e in E if h4x(e)])} | {cell(base)} |')
for k, f in C.items():
    cut = lambda e: h4x(e) or (id(e) in Ts and f(e))
    add.append(f'| {k} | {cell([e for e in E if cut(e)])} | {cell([e for e in E if not cut(e)])} |')
add.append(f"| （全部外す） | {cell([e for e in E if h4x(e) or id(e) in Ts])} | {cell([e for e in E if not (h4x(e) or id(e) in Ts)])} |")
add += ['', '## 水平線が入っている入りで同じ条件（H1 の TL だけに特有か）', '', '| 条件 | TL だけ（H1） | 水平線が入っている |', '|---|---|---|']
Hz = [e for e in E if any(not TLk(k) for k in e['hk'].split('・'))]
for k, f in list(C.items())[:4]: add.append(f'| {k} | {cell([e for e in T if f(e)])} | {cell([e for e in Hz if f(e)])} |')
open(f'{R}/h1tlx.md', 'a').write('\n'.join(add) + '\n'); print('\n'.join(add))
f = lambda e: d1(e) == '5波以上' or gw(e) == '広い' or e['ma'].get('pos') == '間'
cut = lambda e: h4x(e) or (id(e) in Ts and f(e))
s = f"\n| B か C か D（H1 の TL だけに特有の 3 つ） | {cell([e for e in E if cut(e)])} | {cell([e for e in E if not cut(e)])} |"
open(f'{R}/h1tlx.md', 'a').write(s + '\n'); print(s)
