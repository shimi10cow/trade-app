"""1/2 あなた「5 通貨の成績を出して」: eu22 au22 cj22 uj22 ej22 (run22) の入りの数と 2R の割合。前の回し (*21) との比べ、根拠・ダウの向き・H4 の波で分ける。読むだけ。"""
import json, collections
P = [('EURUSD', 'eu21c', 'eu22'), ('AUDUSD', 'aud21', 'au22'), ('CADJPY', 'cj21', 'cj22'), ('USDJPY', 'uj21', 'uj22'), ('EURJPY', 'ej21', 'ej22')]
key = lambda e: (e['t0'], e['te'], e['v']); w = lambda L: (len(L), round(100 * sum(e.get('mfe', 0) >= 2 for e in L) / len(L)) if L else 0)
f = lambda L: '%d・%d%%' % w(L)
out = ['# 5 通貨の成績（1/2、2R＝mfe 2 以上）', '', '## 通貨ごと（前の回し *21 と比べ）', '', '| 通貨 | 前 | 今 | 前からある入り | 今回増えた入り | 消えた入り |', '|---|---|---|---|---|---|']
ALL = []; NEW = set()
for s, a, b in P:
    A = json.load(open(f'results/{a}/all.json')); B = json.load(open(f'results/{b}/all.json')); ka = {key(e) for e in A}; kb = {key(e) for e in B}
    for e in B: e['_s'] = s; e['_new'] = key(e) not in ka
    ALL += B
    out.append(f"| {s} | {f(A)} | {f(B)} | {f([e for e in B if not e['_new']])} | {f([e for e in B if e['_new']])} | {f([e for e in A if key(e) not in kb])} |")
out.append(f"| 5 通貨 | | {f(ALL)} | {f([e for e in ALL if not e['_new']])} | {f([e for e in ALL if e['_new']])} | |")
def tab(title, g, rows=None):
    D = collections.defaultdict(list)
    for e in ALL:
        k = g(e)
        if k is not None: D[k].append(e)
    out.extend(['', f'## {title}', '', '| 分け | 全部 | 前からある | 今回増えた |', '|---|---|---|---|'])
    for k in (rows or sorted(D)):
        L = D.get(k, [])
        if L: out.append(f"| {k} | {f(L)} | {f([e for e in L if not e['_new']])} | {f([e for e in L if e['_new']])} |")
def gk(e):
    k = e.get('hk') or e.get('line') or ''
    return '水平線' if not k.startswith(('推進TL', '調整TL')) else k.replace('推進TL ', 'TL ').replace('調整TL ', 'TL ')
tab('根拠で分ける', gk, ['水平線', 'TL H1', 'TL H4', 'TL D1'])
for tf in ('h1', 'h4', 'd1'):
    tab(f'{tf.upper()} のダウの向き（入りと同じ／逆）', lambda e, tf=tf: None if not e.get(tf) else ('同じ' if e[tf] == e['v'] else '逆'), ['同じ', '逆'])
def tld(e):
    x = [t for t in (e.get('rx') or {}).get('tlx', []) if t.get('dow') is not None]
    return None if not x else ('TL の時間足のダウ：同じ' if x[0]['dow'] > 0 else 'TL の時間足のダウ：逆')
tab('TL の根拠だけ：その TL の時間足のダウ', tld)
def h4n(e):
    o = ((e.get('lab') or {}).get('H4') or {}).get('own')
    return None if not o else (f"{o['ph']} {o['n']}波" if o['n'] < 8 else f"{o['ph']} 8波以上")
D = collections.Counter(h4n(e) for e in ALL)
tab('H4 の波（入りの向きの数え）', h4n, [k for k, _ in sorted(D.items(), key=lambda x: (str(x[0])))])
open('results/rep5_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
