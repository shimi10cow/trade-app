# 12/31 review14: あなた「3 以上で外したとして、外れるトレードでも良い部分があると思う。どんな条件か探して」
#  → results/eu21c/review14.md（読むだけ）。H1 の TL だけ × 20 と 75 の開き 3 以上（9 通貨・全部の入り）の中で、1 つの条件・2 つの組み合わせを全部見て、良い所を探す。
#  「良い」（この時に仮で決めた）：40 件以上・2R 40% 以上・たまたま度 z +2 以上（各通貨の全体と比べる）・10 件以上ある通貨の 6 割以上で全体より高い・前半と後半のどちらも 35% 以上。
#  たまたま確かめ：通貨ごとに結果をばらばらに入れ替えて、同じ探し方を 20 回。
import json, math, collections, itertools, random
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
OUT = [e for e in AL if lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= 3]
def gradeg(g):
    n = len(g)
    if n < 40: return None
    h = sum(x['mfe'] >= 2 for x in g); bys = collections.defaultdict(list)
    for x in g: bys[x['_s']].append(x)
    exp = sum(BASE[s] * len(v) for s, v in bys.items()); var = sum(BASE[s] * (1 - BASE[s]) * len(v) for s, v in bys.items())
    c = [(sum(x['mfe'] >= 2 for x in v) / len(v) > BASE[s]) for s, v in bys.items() if len(v) >= 10]
    a = [x for x in g if x['yr'] <= 2014]; b = [x for x in g if x['yr'] > 2014]
    ra = sum(x['mfe'] >= 2 for x in a) / len(a) if a else 0; rb = sum(x['mfe'] >= 2 for x in b) / len(b) if b else 0
    return dict(n=n, p=h / n, z=(h - exp) / math.sqrt(var), up=sum(c), cnt=len(c), ra=ra, rb=rb, na=len(a), nb=len(b), r=tr(g) / n)
okg = lambda s: s['p'] >= 0.40 and s['z'] >= 2 and s['cnt'] >= 3 and s['up'] >= 0.6 * s['cnt'] and s['ra'] >= 0.35 and s['rb'] >= 0.35
def scan(G):
    res = []
    for k in keys:
        vs = collections.defaultdict(list)
        for e in G: vs[e['_f'][k]].append(e)
        for v, g in vs.items():
            s = gradeg(g)
            if s and okg(s): res.append((f'{k}：{v}', s))
    for k1, k2 in itertools.combinations(keys, 2):
        vs = collections.defaultdict(list)
        for e in G: vs[(e['_f'][k1], e['_f'][k2])].append(e)
        for (v1, v2), g in vs.items():
            s = gradeg(g)
            if s and okg(s): res.append((f'{k1}：{v1} × {k2}：{v2}', s))
    return res
hit = scan(OUT); hit.sort(key=lambda x: -x[1]['z'])
rng = random.Random(2); orig = [e['mfe'] for e in OUT]; idx = collections.defaultdict(list)
for i, e in enumerate(OUT): idx[e['_s']].append(i)
cn = []
for _ in range(20):
    for ii in idx.values():
        m = [orig[i] for i in ii]; rng.shuffle(m)
        for i, x in zip(ii, m): OUT[i]['mfe'] = x
    cn.append(len(scan(OUT)))
for e, x in zip(OUT, orig): e['mfe'] = x
cn.sort()
o = ['# 外れる入り（H1 の TL だけ × 開き 3 以上）の中の良い所', '',
     f"外れる入り：{len(OUT)} 件・2R {100*sum(x['mfe']>=2 for x in OUT)/len(OUT):.0f}%・1 件 {tr(OUT)/len(OUT):+.2f}R。", '',
     '「良い」（仮）：40 件以上・2R 40% 以上・たまたま度 z +2 以上（各通貨の全体と比べる）・10 件以上ある通貨の 6 割以上で全体より高い・前半と後半のどちらも 35% 以上。', '',
     f'**たまたまでどれくらい出るか**：結果をばらばらに入れ替えて 20 回：中央 {cn[10]} 個（{cn[0]}〜{cn[-1]} 個）。実際は **{len(hit)} 個**。', '',
     '| 条件 | 件数 | 2R | 1 件あたり R | たまたま度 z | 全体より高い通貨 | 前半 | 後半 |', '|---|---|---|---|---|---|---|---|']
for nm, s in hit:
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['r']:+.2f} | {s['z']:+.1f} | {s['up']}/{s['cnt']} | {100*s['ra']:.0f}%（{s['na']}） | {100*s['rb']:.0f}%（{s['nb']}） |")
# 参考：1 つの条件で分けた全部（件数 40 以上）
o += ['', '## 参考：1 つの条件で分けた全部（40 件以上、2R の高い順に上 25）', '', '| 条件 | 件数 | 2R | 1 件あたり R | z | 全体より高い通貨 | 前半 | 後半 |', '|---|---|---|---|---|---|---|---|']
one = []
for k in keys:
    vs = collections.defaultdict(list)
    for e in OUT: vs[e['_f'][k]].append(e)
    for v, g in vs.items():
        s = gradeg(g)
        if s: one.append((f'{k}：{v}', s))
for nm, s in sorted(one, key=lambda x: -x[1]['p'])[:25]:
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['r']:+.2f} | {s['z']:+.1f} | {s['up']}/{s['cnt']} | {100*s['ra']:.0f}% | {100*s['rb']:.0f}% |")
open(f'{ER}/results/eu21c/review14.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
