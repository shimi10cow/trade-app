# 12/31 review11: あなた「（全体から“どこでもダメな所”を外す → 残りをマスで分ける）それで行こう進めて」→ results/eu21c/review17.md（読むだけ）
#  元：9 通貨の全部の入り（同じ足・同じ向きは 1 つ＝dup==1）、ユーロドル・AUDUSD は CTDIR=1 の回し直し（eu21c・au21c）。
#  1 つの条件・2 つの条件の組み合わせを全部見て、「どこでもダメ」（この時に仮で決めた、厳しめ）を探す：
#   50 件以上・2R 30% 未満・たまたま度 z −3 以下・10 件以上ある通貨のうち 7 割以上で元より低い・前半（〜2014）と後半（2015〜）のどちらも 30% 未満。
#  たまたま確かめ：通貨ごとに結果をばらばらに入れ替えて同じ探し方を 10 回し、何個出るかを数える。
import json, math, itertools, collections, random, sys
ER = '/home/user/trade-app/research/studies/entry_review'
PAIRS = [('ユーロドル', 'eu21c'), ('AUDUSD', 'au21c'), ('EURJPY', 'ej21'), ('USDJPY', 'uj21'), ('CADJPY', 'cj21'), ('USDCAD', 'uc21'), ('AUDJPY', 'aj21'), ('GBPUSD', 'gu21'), ('GBPJPY', 'gj21')]
GAP = 2.6628476609046245; R31 = 1.34
def load(nm, W):
    R = f'{ER}/results/{W}'; A = json.load(open(f'{R}/all.json')); PB = json.load(open(f'{R}/h1pbx3.json')); RC = json.load(open(f'{R}/rec.json'))
    HS = json.load(open(f'{R}/h1state.json')); LB = {(x['te'], x['v']): x for x in json.load(open(f'{R}/labels.json'))}
    E = [e for e in A if e['dup'] == 1]
    for e in E:
        k = f"{e['t0']},{e['te']},{e['v']}"; e['pbn'] = PB[k]['pba2'] if k in PB else (e['ma'].get('pba') or 0); e['rc'] = RC.get(k) or {}
        e['hs'] = HS.get(f"{e['te']},{e['v']}") or {}; e['ew4'] = ((LB.get((e['te'], e['v'])) or {}).get('ew') or {}).get('H4', {}).get('own') or {}; e['_s'] = nm
    return E
P = [(nm, load(nm, W)) for nm, W in PAIRS]
AL = [e for _, E in P for e in E]
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {})
wv = lambda e, tf: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(own(e, tf).get('n'))
def lt(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    if len(tl) == len(ks): return 'TL だけ（H1）' if {k.split()[-1] for k in tl} == {'H1'} else 'TL だけ（H4・日足）'
    return '水平線だけ' if not tl else '水平線と TL'
pb = lambda e: 'クロス前' if not e['ma'].get('x') else ('押し 1 回目' if e['pbn'] <= 1 else '押し 2 回目' if e['pbn'] == 2 else '押し 3 回目以上')
def bins(x, cuts, names):
    if x is None: return '—'
    for c, n in zip(cuts, names):
        if x < c: return n
    return names[-1]
dw = lambda x: '自分の向き' if x == 1 else '逆向き'
def opn(e, tf):
    d = (e['lab'].get(tf) or {}).get('opp') or {}; n = d.get('n')
    return '逆の数えなし' if not n else f"逆 {n if n < 5 else '5以上'}波（{d.get('ph')}）"
def shape(e):
    if wv(e, 'H4') not in ('4波', '5波以上'): return 'H4 4波より前'
    b, r = e['ew4'].get('b1'), e['ew4'].get('r31')
    if b is True: return '1波を割った'
    if b is False and r is not None: return '割っていない・伸び率 1.34 未満（◎）' if r < R31 else '割っていない・伸び率 1.34 以上'
    return '形が計れない'
def mx(e):
    if not e['ma'].get('x'): return 'クロス前'
    return 'クロス済み・75 が向き' if e['ma'].get('ok') else 'クロス済み・75 が逆か平ら'
FEAT = {'日足の波': lambda e: wv(e, 'D1'), 'H4 の波': lambda e: wv(e, 'H4'), 'H1 の波': lambda e: wv(e, 'H1'),
        'H1 の段階': lambda e: own(e, 'H1').get('ph') or '—', 'H4 の段階': lambda e: own(e, 'H4').get('ph') or '—',
        'H1 逆向きの波': lambda e: opn(e, 'H1'), 'H4 逆向きの波': lambda e: opn(e, 'H4'),
        'H4 4波以降の形': shape, 'MA のクロス': mx, '押し': pb, 'きっかけ': lambda e: e.get('trig') or '—', '段階': lambda e: e.get('stage') or '—',
        '線の種類': lt, '一番近い線': lambda e: str(e.get('gnear')), 'MA との位置': lambda e: e['ma'].get('pos') or '—',
        '20 と 75 の開き': lambda e: bins(e['hs'].get('gap'), (1, 2, GAP), ('1 未満', '1〜2', '2〜2.66', '2.66 以上')),
        '75 からの離れ': lambda e: bins(e['hs'].get('d75'), (0.5, 1, 2), ('0.5 未満', '0.5〜1', '1〜2', '2 以上')),
        '線からの離れ': lambda e: bins(e.get('ldx'), (1, 2, 3), ('1 未満', '1〜2', '2〜3', '3 以上')),
        '4H・1時間のダウ': lambda e: f"4H {dw(e['h4'])}・1時間 {dw(e['h1'])}", '日足 横ばい': lambda e: '横ばい' if e.get('d1flat') else '横ばいでない',
        'H1 高値更新だけ': lambda e: '更新だけ' if e['rc'].get('newhi') else '更新なし'}
for e in AL: e['_f'] = {k: f(e) for k, f in FEAT.items()}
keys = list(FEAT)
# 12/31 review27: あなた「（H1 7波以上は）一旦やめよう。やっぱりデータから切るのを探す方が良さそう。ある程度理にかなっているもので」→ results/eu21c/review27.md（読むだけ）。
#  土台：外す 1 番の後、H4 4波・6波 × H1 押し 2 回目以上（9 通貨・1483 件）。土台の中の悪い所を探す（1 つの条件と 2 つの組み合わせ、たまたま確かめ 20 回）。強い所は出さない。
# (from review20) 12/31 review20: あなた「（H4 4波以降の中を掘る）そうしよう。4波以降でここからいくつか作りたいね。◎に拘らないで考えて」→ results/eu21c/review27.md（読むだけ）。
#  外す 1 番の後の残りのうち、H4 の自分の向きの波が 4 以上（9 通貨）。土台の中で：1 つの条件ごとの表、2 つの組み合わせで悪い所・強い所（基準は各通貨の土台の 2R と比べる）、たまたま確かめ 10 回。
# (from review17)
#  外す 1 番（H1 の TL だけ × 開き 3 以上）を外した残り（9 通貨・13400 件）で、review11 と同じ探し方（同じ基準、たまたま確かめ 10 回）。
G3_ = lambda e: lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= 3
P = [(nm, [e for e in E if not G3_(e) and (own(e, 'H4').get('n') or 0) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]) for nm, E in P]; AL = [e for _, E in P for e in E]
BASE = {nm: sum(x['mfe'] >= 2 for x in E) / len(E) for nm, E in P}
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
def grade(g):
    n = len(g)
    if n < 30: return None
    h = sum(x['mfe'] >= 2 for x in g); bys = collections.defaultdict(list)
    for x in g: bys[x['_s']].append(x)
    exp = sum(BASE[s] * len(v) for s, v in bys.items()); var = sum(BASE[s] * (1 - BASE[s]) * len(v) for s, v in bys.items())
    c = [(sum(x['mfe'] >= 2 for x in v) / len(v) < BASE[s]) for s, v in bys.items() if len(v) >= 10]
    a = [x for x in g if x['yr'] <= 2014]; b = [x for x in g if x['yr'] > 2014]
    ra = sum(x['mfe'] >= 2 for x in a) / len(a) if a else 1; rb = sum(x['mfe'] >= 2 for x in b) / len(b) if b else 1
    return dict(n=n, p=h / n, z=(h - exp) / math.sqrt(var), dn=sum(c), cnt=len(c), ra=ra, rb=rb, na=len(a), nb=len(b), dr=-tr(g))
BAD = lambda s: s['n'] >= 50 and s['p'] < 0.30 and s['z'] <= -2.0 and s['cnt'] >= 5 and s['dn'] >= 0.6 * s['cnt'] and s['ra'] < 0.32 and s['rb'] < 0.32
GOOD = lambda s: s['n'] >= 150 and s['p'] >= 0.38 and s['z'] >= 2.5 and s['cnt'] >= 5 and (s['cnt'] - s['dn']) >= 0.6 * s['cnt'] and s['ra'] >= 0.36 and s['rb'] >= 0.36
ok = BAD
def scan(keep=False):
    res = []
    for k in keys:
        vs = collections.defaultdict(list)
        for e in AL: vs[e['_f'][k]].append(e)
        for v, g in vs.items():
            s = grade(g)
            if s and (keep or ok(s)): res.append((f'{k}：{v}', s, g))
    for k1, k2 in itertools.combinations(keys, 2):
        vs = collections.defaultdict(list)
        for e in AL: vs[(e['_f'][k1], e['_f'][k2])].append(e)
        for (v1, v2), g in vs.items():
            s = grade(g)
            if s and (keep or ok(s)): res.append((f'{k1}：{v1} × {k2}：{v2}', s, g))
    return res

L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {-s['dr']/s['n']:+.2f} | {-s['dr']:+d}R | {s['z']:+.1f} | {s['cnt']-s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% |"
H = '| 分け方 | 件数 | 2R | 1 件あたり R | 合計 | たまたま度 z | 土台より高い通貨 | 前半・後半 |'; HL = '|---|---|---|---|---|---|---|---|'
o = ['# H4 4波・6波 × H1 押し 2 回目以上の中で、外す所を探す（9 通貨、外す 1 番の後）', '', f"土台：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%・合計 {tr(AL):+d}R。z と「土台より高い通貨」は、各通貨の土台の 2R と比べた値。", '',
     '| 通貨 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P), '| 土台の 2R（件数） | ' + ' | '.join(f"{100*BASE[nm]:.0f}%（{len(E)}）" for nm, E in P) + ' |', '', '## 1 つの条件ごと（30 件以上）', '']
for k in keys:
    vs = collections.defaultdict(list)
    for e in AL: vs[e['_f'][k]].append(e)
    rows = [(v, grade(g)) for v, g in sorted(vs.items()) if len(g) >= 30]
    if len(rows) < 2: continue
    o += [f'### {k}', '', H, HL] + [L(v, s_) for v, s_ in rows] + ['']
def run(crit):
    global ok
    ok = crit; return scan()
def null(crit):
    rng = random.Random(1); orig = [e['mfe'] for e in AL]; idx = collections.defaultdict(list)
    for i, e in enumerate(AL): idx[e['_s']].append(i)
    c = []
    for _ in range(NS):
        for ii in idx.values():
            m = [orig[i] for i in ii]; rng.shuffle(m)
            for i, x in zip(ii, m): AL[i]['mfe'] = x
        c.append(len(run(crit)))
    for e, x in zip(AL, orig): e['mfe'] = x
    return sorted(c)
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
for nm, crit, desc, rev in (('悪い所', BAD, '50 件以上・2R 30% 未満・z −2 以下・6 割以上の通貨で土台より低い・前半後半とも 32% 未満', False),):
    hit = run(crit); hit.sort(key=lambda x: (-1 if rev else 1) * x[1]['z']); c = null(crit)
    o += [f'## 2 つの組み合わせまで：{nm}', '', f'基準（仮）：{desc}。', '', f'たまたまでどれくらい出るか：{NS} 回で中央 {c[len(c)//2]} 個（{c[0]}〜{c[-1]} 個）。実際は **{len(hit)} 個**。', '', H, HL] + [L(a, b) for a, b, _ in hit] + ['']
open(f'{ER}/results/eu21c/review27.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
