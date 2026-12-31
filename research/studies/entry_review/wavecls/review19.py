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
# 12/31 review19: あなた「ある程度データも考慮して、広めにエッジのある『ここから行こう』という候補をたくさん出して。言葉でも説明できるのがよい。それぞれが EA になっていくイメージ」
#  → results/eu21c/review19.md（読むだけ）。外す 1 番の後の残り（9 通貨）で、(1) 言葉で説明できる広い土台を並べて数える、(2) 件数の多いマス（700 件以上）をデータから拾う（たまたま確かめ 10 回）。
# (from review18) 強いマスを探す。
# (from review17) 12/31 review17: 次に消す候補の洗い直し。
#  外す 1 番（H1 の TL だけ × 開き 3 以上）を外した残り（9 通貨・13400 件）で、review11 と同じ探し方（同じ基準、たまたま確かめ 10 回）。
G3_ = lambda e: lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= 3
P = [(nm, [e for e in E if not G3_(e)]) for nm, E in P]; AL = [e for _, E in P for e in E]
BASE = {nm: sum(x['mfe'] >= 2 for x in E) / len(E) for nm, E in P}
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
def grade(g):
    n = len(g)
    if n < 50: return None
    h = sum(x['mfe'] >= 2 for x in g); bys = collections.defaultdict(list)
    for x in g: bys[x['_s']].append(x)
    exp = sum(BASE[s] * len(v) for s, v in bys.items()); var = sum(BASE[s] * (1 - BASE[s]) * len(v) for s, v in bys.items())
    c = [(sum(x['mfe'] >= 2 for x in v) / len(v) < BASE[s]) for s, v in bys.items() if len(v) >= 10]
    a = [x for x in g if x['yr'] <= 2014]; b = [x for x in g if x['yr'] > 2014]
    ra = sum(x['mfe'] >= 2 for x in a) / len(a) if a else 1; rb = sum(x['mfe'] >= 2 for x in b) / len(b) if b else 1
    return dict(n=n, p=h / n, z=(h - exp) / math.sqrt(var), dn=sum(c), cnt=len(c), ra=ra, rb=rb, na=len(a), nb=len(b), dr=-tr(g))
ok = lambda s: s['n'] >= 700 and s['p'] >= 0.36 and s['z'] >= 2 and s['cnt'] >= 5 and (s['cnt'] - s['dn']) >= 0.6 * s['cnt'] and s['ra'] >= 0.34 and s['rb'] >= 0.34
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


o4 = lambda e, tf: own(e, tf).get('n') or 0; op = lambda e, tf: ((e['lab'].get(tf) or {}).get('opp') or {}).get('n') or 0
ph4 = lambda e: own(e, 'H4').get('ph'); K_ = lambda e: e.get('kinds') or []
dm = lambda e: o4(e, 'H4') >= 4 and e['ew4'].get('b1') is False and e['ew4'].get('r31') is not None and e['ew4']['r31'] < 1.34
BASES = [
 ('◎ H4 4波以降・1波を割っていない・伸び率 1.34 未満', 'できあがった H4 のトレンドで、勢いが残っている押し', dm),
 ('H4 4波以降（全部）', 'H4 のトレンドが一度できた後の押し', lambda e: o4(e, 'H4') >= 4),
 ('H4 2波', 'H4 のトレンドの最初の押し', lambda e: o4(e, 'H4') == 2),
 ('H4 押し中（2・4・6波…）', 'H4 が戻っている途中で、その押しの終わりを拾う', lambda e: ph4(e) == '押し'),
 ('H4 推進中（1・3・5波…）', 'H4 が伸びている途中で、H1 の押しを拾う', lambda e: ph4(e) == '推進'),
 ('H4 押し中 × 1時間のダウが自分の向き', 'H4 の押しの途中で、1時間がもう戻った', lambda e: ph4(e) == '押し' and e['h1'] == 1),
 ('4H のダウ逆向き・1時間のダウ自分の向き', 'H4 はダウで逆向きになるほど押したが、1時間は戻った', lambda e: e['h4'] == -1 and e['h1'] == 1),
 ('H1 の調整が 4波以上', '向かってくる H1 の調整が 2 回押して形になった', lambda e: op(e, 'H1') >= 4),
 ('H1 の調整が 2波以上', '向かってくる H1 の調整が 1 回は押した（1 本だけではない）', lambda e: op(e, 'H1') >= 2),
 ('H4 の調整が 2波以上', '向かってくる H4 の調整が形になり始めた', lambda e: op(e, 'H4') >= 2),
 ('H1 の調整 4波以上 × 1時間のダウが自分の向き', 'H1 の調整が形になって終わり、1時間が戻った', lambda e: op(e, 'H1') >= 4 and e['h1'] == 1),
 ('日足のダウが自分の向き × H4 押し中', '日足の流れの中で、H4 の押し目', lambda e: e.get('d1') == 1 and ph4(e) == '押し'),
 ('日足 4波', '日足のトレンドができた後の押しの中', lambda e: o4(e, 'D1') == 4),
 ('根拠が 2回止まった か ダブルボトムのネック', '何度も止まった線、形のネックで入る', lambda e: any(k in ('2回止まった', 'ダブルボトムのネック') for k in K_(e))),
 ('H1 の MA がクロス済み・75 が向き × 押し 2 回目', 'H1 のトレンドができて 2 回目の押し', lambda e: e['_f']['MA のクロス'] == 'クロス済み・75 が向き' and e['_f']['押し'] == '押し 2 回目'),
 ('H1 の MA がクロス前', 'H1 の流れが変わる前、上の足の押しの終わりで入る', lambda e: e['_f']['MA のクロス'] == 'クロス前'),
 ('段階「進んだ」', '押しの中の、真ん中あたり', lambda e: e['_f']['段階'] == '進んだ'),
]
L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {-s['dr']/s['n']:+.2f} | {-s['dr']:+d}R | {s['z']:+.1f} | {s['cnt']-s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% |"
H = '| 土台 | 件数 | 2R | 1 件あたり R | 合計 | たまたま度 z | 全体より高い通貨 | 前半・後半 |'; HL = '|---|---|---|---|---|---|---|---|'
o = ['# 広めの土台の候補（9 通貨、外す 1 番の後の残り）', '', f"元：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%・合計 {tr(AL):+d}R。「1 件あたり R」は 2R で +2、届かなければ −1 の目安。", '',
     '## (1) 言葉で説明できる土台', '', '| 土台 | 言葉にすると |', '|---|---|'] + [f'| {a} | {b} |' for a, b, _ in BASES] + ['', H, HL]
G = {}
for a, b, f in BASES:
    g = [e for e in AL if f(e)]; G[a] = g; o.append(L(a, grade(g)))
o += ['', '### 通貨ごとの 2R', '', '| 土台 | ' + ' | '.join(nm for nm, _ in P) + ' |', '|---|' + '---|' * len(P)]
for a, _, _ in BASES:
    o.append(f'| {a} | ' + ' | '.join((lambda v: f"{100*sum(x['mfe']>=2 for x in v)/len(v):.0f}%" if v else '—')([x for x in G[a] if x['_s'] == p]) for p, _ in P) + ' |')
o += ['', '### ◎ との重なり（その土台のうち ◎ にも入る割合）', '', '| 土台 | ◎ にも入る | ◎ に入らない所の 2R |', '|---|---|---|']
for a, _, _ in BASES[1:]:
    g = G[a]; r = [e for e in g if not dm(e)]
    o.append(f"| {a} | {100*sum(dm(e) for e in g)/len(g):.0f}% | {100*sum(x['mfe']>=2 for x in r)/len(r):.0f}%（{len(r)}） |" if r else f'| {a} | 100% | — |')
hit = scan(); hit.sort(key=lambda x: -x[1]['z'])
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
rng = random.Random(1); orig = [e['mfe'] for e in AL]; idx = collections.defaultdict(list)
for i, e in enumerate(AL): idx[e['_s']].append(i)
cnts = []
for _ in range(NS):
    for ii in idx.values():
        m = [orig[i] for i in ii]; rng.shuffle(m)
        for i, x in zip(ii, m): AL[i]['mfe'] = x
    cnts.append(len(scan()))
for e, x in zip(AL, orig): e['mfe'] = x
cnts.sort()
o += ['', '## (2) データから拾った件数の多いマス', '', '基準（この時に仮で決めた）：700 件以上・2R 36% 以上・z +2 以上・6 割以上の通貨で全体より高い・前半後半とも 34% 以上。1 つの条件と 2 つの組み合わせを全部見た。', '',
      f'たまたまでどれくらい出るか：{NS} 回で中央 {cnts[len(cnts)//2]} 個（{cnts[0]}〜{cnts[-1]} 個）。実際は **{len(hit)} 個**。', '', H.replace('土台', 'マス'), HL]
for nm, s_, g_ in hit: o.append(L(nm, s_))
open(f'{ER}/results/eu21c/review19.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
