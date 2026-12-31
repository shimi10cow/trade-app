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
# 12/31 review17: あなた「次に消す候補を改めて洗い直して欲しい。言語化して説明できるやつがよい」→ results/eu21c/review17.md（読むだけ）。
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
ok = lambda s: s['p'] < 0.30 and s['z'] <= -3 and s['cnt'] >= 5 and s['dn'] >= 0.7 * s['cnt'] and s['ra'] < 0.30 and s['rb'] < 0.30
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
hit = scan(); hit.sort(key=lambda x: x[1]['z'])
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
o = ['# 外す 1 番を外した残りから、次の「どこでもダメな所」を探す（9 通貨）', '',
     f"元：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%・目安の合計 {tr(AL):+d}R。", '',
     '「どこでもダメ」（仮、厳しめ）：50 件以上・2R 30% 未満・たまたま度 z −3 以下・10 件以上ある通貨のうち 7 割以上で元より低い・前半（〜2014）と後半（2015〜）のどちらも 30% 未満。', '',
     f'**たまたまでどれくらい出るか**：結果をばらばらに入れ替えて同じ探し方を {NS} 回した時に出た数：中央 {cnts[len(cnts)//2]} 個（{cnts[0]}〜{cnts[-1]} 個）。実際は **{len(hit)} 個**。', '',
     '| 条件 | 件数 | 2R | たまたま度 z | 元より低い通貨 | 前半 | 後半 | 外すと増える R |', '|---|---|---|---|---|---|---|---|']
for nm, s, g in hit:
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['z']:+.1f} | {s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%（{s['na']}） | {100*s['rb']:.0f}%（{s['nb']}） | {s['dr']:+d}R |")
# 今の 1 段目・2 段目を同じ物差しで
ref = {'1a：クロス済み・75 が逆か平ら': lambda e: e['_f']['MA のクロス'] == 'クロス済み・75 が逆か平ら',
       '1b：クロス済み・75 が向き × H1 推進 7 波以上': lambda e: e['_f']['MA のクロス'] == 'クロス済み・75 が向き' and own(e, 'H1').get('ph') == '推進' and (own(e, 'H1').get('n') or 0) >= 7,
       '2 段目：H1 の TL だけ × 開き 2.66 以上': lambda e: lt(e) == 'TL だけ（H1）' and (e['hs'].get('gap') or 0) >= GAP}
o += ['', '## 参考：今の 1 段目・2 段目を同じ物差しで', '', '| 条件 | 件数 | 2R | z | 元より低い通貨 | 前半 | 後半 | 外すと増える R | どこでもダメに入るか |', '|---|---|---|---|---|---|---|---|---|']
for nm, f in ref.items():
    s = grade([e for e in AL if f(e)])
    o.append(f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['z']:+.1f} | {s['dn']}/{s['cnt']} | {100*s['ra']:.0f}% | {100*s['rb']:.0f}% | {s['dr']:+d}R | {'入る' if ok(s) else '入らない'} |")
# 全部外した時
cut = set(); [cut.update(id(e) for e in g) for _, _, g in hit]
keep = [e for e in AL if id(e) not in cut]; out = [e for e in AL if id(e) in cut]
if out:
    o += ['', '## 上の「どこでもダメ」を全部外した時', '', f"外れる {len(out)} 件（2R {100*sum(x['mfe']>=2 for x in out)/len(out):.0f}%）。残り {len(keep)} 件・2R {100*sum(x['mfe']>=2 for x in keep)/len(keep):.0f}%・合計 {tr(keep):+d}R（{tr(keep)-tr(AL):+d}R）・1 件 {tr(keep)/len(keep):+.2f}R。", '',
          '| 通貨 | 元 | 外した後 |', '|---|---|---|']
    for nm, E in P:
        a = E; b = [e for e in keep if e['_s'] == nm]
        o.append(f"| {nm} | {100*sum(x['mfe']>=2 for x in a)/len(a):.0f}%（{len(a)}）{tr(a)/len(a):+.2f} | {100*sum(x['mfe']>=2 for x in b)/len(b):.0f}%（{len(b)}）{tr(b)/len(b):+.2f} |")
open(f'{ER}/results/eu21c/review17.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
