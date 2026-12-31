# 12/31 review24: あなた「（押しで分ける → 組ごとに根拠 → 最後にそぎ落とす）次にやること進めて」→ results/eu21c/review24.md（読むだけ）。
#  土台：外す 1 番の後、H4 の 4波か 6波（押し）、9 通貨。H1 の押し（クロス前・1・2・3 回目以上）の 4 組。組ごとの全体・通貨ごと・前半後半、
#  根拠の線（線の種類・一番近い線・水平線の種類）、21 の見方それぞれを 4 組並べた表。各マスは 2R（件数）、件数 30 未満に「・」。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0
B = [e for e in AL if n4(e) in (4, 6)]
GR = [('クロス前', 'クロス前'), ('押し 1 回目', '押し 1 回目'), ('押し 2 回目', '押し 2 回目'), ('押し 3 回目以上', '押し 3 回目以上')]
G = {nm: [e for e in B if e['_f']['押し'] == v] for nm, v in GR}
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
R2 = lambda g: (f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）" + ('・' if len(g) < 30 else '')) if g else '—'
o = ['# H4 4波・6波の押しを、H1 の押しで 4 組に分ける（9 通貨、外す 1 番の後）', '', f"土台：{len(B)} 件・2R {100*sum(x['mfe']>=2 for x in B)/len(B):.0f}%・合計 {tr(B):+d}R。各マスは 2R（件数）、件数 30 未満に「・」（少なくて当てにならない）。", '',
     '## 組ごとの全体', '', '| 組 | 件数 | 2R | 1 件あたり R | 合計 | 前半 | 後半 | H4 4波 | H4 6波 |', '|---|---|---|---|---|---|---|---|---|']
for nm, g in G.items():
    o.append(f"| {nm} | {len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g):.0f}% | {tr(g)/len(g):+.2f} | {tr(g):+d}R | {R2([e for e in g if e['yr']<=2014])} | {R2([e for e in g if e['yr']>2014])} | {R2([e for e in g if n4(e)==4])} | {R2([e for e in g if n4(e)==6])} |")
o += ['', '## 通貨ごと', '', '| 組 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
for nm, g in G.items(): o.append(f'| {nm} | ' + ' | '.join(R2([x for x in g if x['_s'] == p]) for p, _ in P) + ' |')
def mat(title, f, vals=None):
    vs = vals or sorted({f(e) for e in B})
    r = [f'## {title}', '', '| 分け方 | ' + ' | '.join(G) + ' |', '|---|' + '---|' * len(G)]
    for v in vs:
        cells = [R2([e for e in G[nm] if f(e) == v]) for nm in G]
        if any(c != '—' for c in cells): r.append(f'| {v} | ' + ' | '.join(cells) + ' |')
    return r + ['']
o += ['']
o += mat('根拠：線の種類', lambda e: e['_f']['線の種類'])
o += mat('根拠：一番近い線', lambda e: e['_f']['一番近い線'])
K = lambda e: e.get('kinds') or []
hz = sorted({k for e in B for k in K(e) if not k.startswith('推進TL')})
o += ['## 根拠：水平線の種類（入った時の根拠にその水平線がある、重なりあり）', '', '| 水平線 | ' + ' | '.join(G) + ' |', '|---|' + '---|' * len(G)]
for k in hz + ['推進TL H1', '推進TL H4', '推進TL D1']:
    o.append(f'| {k} | ' + ' | '.join(R2([e for e in G[nm] if k in K(e)]) for nm in G) + ' |')
o += ['', '## ほかの見方（1 つの条件）', '']
for k in keys:
    if k in ('押し', 'MA のクロス', 'H4 の段階', 'H4 の波', '線の種類', '一番近い線'): continue
    o += mat(k, lambda e, k=k: e['_f'][k])
open(f'{ER}/results/eu21c/review24.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
