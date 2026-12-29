# 12/29 あなた「（H1 の TL だけの入りで）開きが広いは消して OK」「日足 5波以上は広い。5波なら弱いのか、7・8波も弱いのか、その時の 4H の波はどうか」→ 読むだけ。
import json, numpy as np
R = '/home/user/trade-app/research/studies/entry_review/results/full20'
A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep1.json'))}; H = json.load(open(f'{R}/h1state.json'))
E = [e for e in A if (e['t0'], e['te'], e['v']) in K and e['dup'] == 1]
for e in E: e['hs'] = H.get(f"{e['te']},{e['v']}", {})
TLk = lambda s: s.startswith('推進TL')
isT = lambda e: all(TLk(k) for k in e['hk'].split('・')) and {k.split()[-1] for k in e['hk'].split('・')} == {'H1'}
T = [e for e in E if isT(e)]; Hz = [e for e in E if any(not TLk(k) for k in e['hk'].split('・'))]
GAP = float(np.percentile([e['hs']['gap'] for e in T if e['hs'].get('gap') is not None], 66.7))
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g)
def cell(g):
    if not g: return '—'
    p = r2(g); a = [x for x in g if x['yr'] % 2 == 0]; b = [x for x in g if x['yr'] % 2]
    return f"{round(100*p)}%（{len(g)}）{3*p-1:+.2f} 偶{round(100*r2(a)) if a else '—'}・奇{round(100*r2(b)) if b else '—'}"
own = lambda e, tf: (e['lab'].get(tf) or {}).get('own')
dn = lambda e: (lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 8 else '9波以上')(own(e, 'D1'))
hn = lambda e: (lambda s: '数えなし' if not s else f"{s['n']}波" if s['n'] <= 4 else '5波以上')(own(e, 'H4'))
cutG = lambda e: isT(e) and (e['hs'].get('gap') or 0) >= GAP
out = [f'# 日足 5波以上の中身（H1 の TL だけ／水平線が入っている）', '', f'開きが広い の境目：20 と 75 の開き {GAP:.2f} ATR 以上（H1 の TL だけの入りの上 1/3）。', '',
       '## 日足の波を 1 つずつ', '', '| 日足 | H1 の TL だけ | 水平線が入っている |', '|---|---|---|']
for k in ('1波', '2波', '3波', '4波', '5波', '6波', '7波', '8波', '9波以上', '数えなし'):
    out.append(f'| {k} | {cell([e for e in T if dn(e) == k])} | {cell([e for e in Hz if dn(e) == k])} |')
D5 = [e for e in T if own(e, 'D1') and own(e, 'D1')['n'] >= 5]
out += ['', f'## H1 の TL だけ × 日足 5波以上（{len(D5)} 件）× 4H の波', '', '| 4H | 2R |', '|---|---|']
for k in ('1波', '2波', '3波', '4波', '5波以上', '数えなし'): out.append(f'| {k} | {cell([e for e in D5 if hn(e) == k])} |')
out += ['', '## 同じく、開きが広い（もう消す分）を除いた後', '', '| 4H | 2R |', '|---|---|']
for k in ('1波', '2波', '3波', '4波', '5波以上'): out.append(f'| {k} | {cell([e for e in D5 if hn(e) == k and not cutG(e)])} |')
out += ['', '## 開きが広い を外した後', '', f'外す：{cell([e for e in E if cutG(e)])}　残り：{cell([e for e in E if not cutG(e)])}']
open(f'{R}/d1w5.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
json.dump([[e['t0'], e['te'], e['v']] for e in E if not cutG(e)], open(f'{R}/keep2a.json', 'w'))
