# 12/31 review35: あなた「決済は参考程度に置いといて、ここからカットしていかないと使えるものにならん。カットして良くなったかを見る物差しとして、ルールをあまり足していない A2（+1.5R から H1）がいい。何でカットしていくか、やってみて」
#  → results/eu21c/review35.md（読むだけ）。10 通貨の枝（1639 件）、物差し＝A2 の R（exit1.json）。1 つの条件と 2 つの組み合わせ（_f の 21 の見方）で、
#  外すと合計 R が増える組を探す。基準（仮）：60 件以上・1 件あたり R が枝より 0.15 以上低い・前半後半とも枝より低い・6 割以上の通貨でその通貨の枝より低い。
#  たまたま確かめ：通貨の中で R を 20 回混ぜて、同じ基準で何個出るか。
import sys, json, random, itertools, numpy as np; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('AUDUSD', 'au21c'), ", "").replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]"))
n4 = lambda e: own(e, 'H4').get('n') or 0
B = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
X = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
for e in B: e['r2'] = X[(e['_s'], e['te'], e['v'])]
KEYS = list(B[0]['_f']); PR = sorted({e['_s'] for e in B})
def base(es, key='r2'):
    return np.mean([e[key] for e in es]), {p: np.mean([e[key] for e in es if e['_s'] == p]) for p in PR}, np.mean([e[key] for e in es if e['yr'] <= 2014]), np.mean([e[key] for e in es if e['yr'] > 2014])
def grade(g, BS, key='r2'):
    if len(g) < 60: return None
    m0, pb, a0, b0 = BS; r = [e[key] for e in g]; m = np.mean(r)
    a = [e[key] for e in g if e['yr'] <= 2014]; b = [e[key] for e in g if e['yr'] > 2014]
    cnt = dn = 0
    for p in PR:
        x = [e[key] for e in g if e['_s'] == p]
        if len(x) >= 5: cnt += 1; dn += np.mean(x) < pb[p]
    return dict(n=len(g), m=m, tot=sum(r), a=np.mean(a) if a else 0, b=np.mean(b) if b else 0, cnt=cnt, dn=dn, ok=m <= m0 - 0.15 and a and b and np.mean(a) < a0 and np.mean(b) < b0 and cnt >= 5 and dn >= 0.6 * cnt)
GR = []
for k in KEYS:
    for v in sorted({e['_f'][k] for e in B}): GR.append((f'{k}：{v}', lambda e, k=k, v=v: e['_f'][k] == v))
SING = list(GR)
for (n1, f1), (n2, f2) in itertools.combinations(SING, 2):
    if n1.split('：')[0] != n2.split('：')[0]: GR.append((f'{n1} × {n2}', lambda e, f1=f1, f2=f2: f1(e) and f2(e)))
def scan(key='r2'):
    BS = base(B, key); out = []
    for nm, f in GR:
        g = [e for e in B if f(e)]; s = grade(g, BS, key)
        if s and s['ok']: out.append((nm, s))
    return out
hits = scan(); null = []
for t in range(20):
    random.seed(t)
    for p in PR:
        es = [e for e in B if e['_s'] == p]; rs = [e['r2'] for e in es]; random.shuffle(rs)
        for e, r in zip(es, rs): e['rn'] = r
    null.append(len(scan('rn')))
m0, pb, a0, b0 = base(B)
o = ['# 枝の中のカット探し（物差し＝A2 の R、10 通貨）', '', f'枝：{len(B)} 件・合計 {sum(e["r2"] for e in B):+.0f}R・1 件あたり {m0:+.3f}R（前半 {a0:+.3f}・後半 {b0:+.3f}）。', '',
     '基準（仮）：60 件以上・1 件あたり R が枝より 0.15 以上低い・前半後半とも枝より低い・6 割以上の通貨でその通貨の枝より低い。', '',
     f'たまたまで出る数：20 回で中央 {int(np.median(null))} 個（{min(null)}〜{max(null)} 個）。実際は **{len(hits)} 個**。', '',
     '| 分け方 | 件数 | 1 件あたり R | 合計 R（外すと増える分） | 前半・後半 | 枝より低い通貨 |', '|---|---|---|---|---|---|']
for nm, s in sorted(hits, key=lambda x: x[1]['tot'])[:40]:
    o.append(f"| {nm} | {s['n']} | {s['m']:+.2f} | {s['tot']:+.0f}（{-s['tot']:+.0f}） | {s['a']:+.2f}・{s['b']:+.2f} | {s['dn']}/{s['cnt']} |")
o += ['', '## 1 つの条件ごと（60 件以上、全部）', '', '| 分け方 | 件数 | 1 件あたり R | 合計 R | 前半・後半 | 枝より低い通貨 |', '|---|---|---|---|---|---|']
for nm, f in SING:
    g = [e for e in B if f(e)]; s = grade(g, (m0, pb, a0, b0))
    if s: o.append(f"| {nm} | {s['n']} | {s['m']:+.2f} | {s['tot']:+.0f} | {s['a']:+.2f}・{s['b']:+.2f} | {s['dn']}/{s['cnt']} |")
o += ['', '## 通貨ごと', '', '| 通貨 | 件数 | 1 件あたり R | 合計 R | 前半・後半 |', '|---|---|---|---|---|']
for p in PR:
    g = [e for e in B if e['_s'] == p]
    o.append(f"| {p} | {len(g)} | {np.mean([e['r2'] for e in g]):+.2f} | {sum(e['r2'] for e in g):+.0f} | {np.mean([e['r2'] for e in g if e['yr']<=2014]):+.2f}・{np.mean([e['r2'] for e in g if e['yr']>2014]):+.2f} |")
open(f'{ER}/results/eu21c/review35.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o[:60]))
