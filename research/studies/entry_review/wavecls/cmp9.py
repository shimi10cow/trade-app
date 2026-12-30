# 12/30 cmp9: 9 通貨（ユーロドル・AUDUSD・EURJPY・USDJPY・CADJPY・USDCAD・AUDJPY・GBPUSD・GBPJPY）を同じマスで並べる → results/gj21/cmp9.md（読むだけ）\n# (from cmpsymR) 12/30 cmpsymR: あなた「今のユーロドル・AUDUSD に、3R・4R・5R の届いた率を足して、強い・弱いマスの表を見直す」→ results/aud21/cmpsymR.md（読むだけ、回し直しなし）
#  届いた＝損切りに当たる前（30 日まで、同じ足で両方触れたら損切り）に nR 伸びた（mfe ≥ n）。期待値＝n×届いた率 −（1−届いた率）：nR で利確・届かなければ −1R とした目安（30 日で終わったものも −1R 扱い）
# (from cmpsym) 12/30 あなた「並べて」（ユーロドルで見た弱いマスが AUDUSD でも弱いか）→ 2 段目の後（keep2a）で、同じマスを 2 通貨で並べる（読むだけ）→ results/aud21/cmpsym.md
#  定義は weak21.py・h4ph.py・d1w1.py と同じ（押しは案 D、波は入った時点の数え、H4・1時間のダウは自分の向き＝買いなら上昇）
import json, numpy as np
ER = '/home/user/trade-app/research/studies/entry_review'
def load(W):
    R = f'{ER}/results/{W}'; A = json.load(open(f'{R}/all.json')); K = {tuple(x) for x in json.load(open(f'{R}/keep2a.json'))}; PB = json.load(open(f'{R}/h1pbx3.json'))
    RC = json.load(open(f'{R}/rec.json')); HS = json.load(open(f'{R}/h1state.json')); LB = {(x['te'], x['v']): x for x in json.load(open(f'{R}/labels.json'))}
    E = [e for e in A if (e['t0'], e['te'], e['v']) in K]
    for e in E:
        k = f"{e['t0']},{e['te']},{e['v']}"; e['pbn'] = PB[k]['pba2'] if k in PB else (e['ma'].get('pba') or 0); e['rc'] = RC[k]; e['hs'] = HS.get(f"{e['te']},{e['v']}") or {}
        e['ew4'] = ((LB.get((e['te'], e['v'])) or {}).get('ew') or {}).get('H4', {}).get('own') or {}
    return E
EU, AU, EJ, UJ, CJ, UC = load('full21'), load('aud21'), load('ej21'), load('uj21'), load('cj21'), load('uc21'); AJ = load('aj21'); GU = load('gu21'); GJ = load('gj21'); P3 = (('ユーロドル', EU), ('AUDUSD', AU), ('EURJPY', EJ), ('USDJPY', UJ), ('CADJPY', CJ), ('USDCAD', UC), ('AUDJPY', AJ), ('GBPUSD', GU), ('GBPJPY', GJ))
own = lambda e, tf: ((e['lab'].get(tf) or {}).get('own') or {}).get('n')
wv = lambda e, tf: (lambda n: '数えなし' if not n else f'{n}波' if n < 5 else '5波以上')(own(e, tf))
def lt(e):
    ks = e['hk'].split('・'); tl = [k for k in ks if k.startswith('推進TL')]
    if len(tl) == len(ks): return 'TL だけ（H1）' if {k.split()[-1] for k in tl} == {'H1'} else 'TL だけ（H4・日足）'
    return '水平線だけ' if not tl else '水平線と TL'
pb = lambda e: 'クロス前' if not e['ma'].get('x') else ('押し 1 回目' if e['pbn'] <= 1 else '押し 2 回目' if e['pbn'] == 2 else '押し 3 回目以上')
gap = lambda e: (lambda g: '—' if g is None else '狭い（1 未満）' if g < 1 else '中（1〜2）' if g < 2 else '広い（2 以上）')(e['hs'].get('gap'))
dw = lambda x: '自分の向き' if x == 1 else '逆向き'
R31 = 1.34   # h4ph の 3 等分の上の境（EURUSD）
b1 = lambda e: e['ew4'].get('b1'); r31 = lambda e: e['ew4'].get('r31')
RS = (2, 3, 4, 5)
rr = lambda g, n: sum(x['mfe'] >= n for x in g) / len(g)
r2 = lambda g: rr(g, 2)
ev = lambda g, n: n * rr(g, n) - (1 - rr(g, n))
def cell(g):
    if not g: return '—'
    return f"{round(100*rr(g, 2))}・{round(100*rr(g, 3))}（{len(g)}）"
def mark(f):   # 2R で決める（12/30）：その通貨の全体より 5 ポイント以上高い＝強・低い＝弱。10 件未満は数えない
    s = []
    for _, E in P3:
        g = [e for e in E if f(e)]
        s.append(None if len(g) < 10 else r2(g) - r2(E))
    ok = [x for x in s if x is not None]; st = sum(x >= 0.05 for x in ok); wk = sum(x <= -0.05 for x in ok)
    if len(ok) < 2: return '件数少'
    if wk == len(ok): return f'**弱 {wk}/{len(ok)}**'
    if st == len(ok): return f'**強 {st}/{len(ok)}**'
    if wk and st: return f'割れる（強{st}・弱{wk}）'
    return f'弱 {wk}/{len(ok)}' if wk else f'強 {st}/{len(ok)}' if st else '差なし'
def table(title, rows):
    o = [f'### {title}', '', '| マス | ユーロドル | AUDUSD | EURJPY | USDJPY | CADJPY | USDCAD | AUDJPY | GBPUSD | GBPJPY | 判定（2R） |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for name, f in rows: o.append(f"| {name} | {' | '.join(cell([e for e in E if f(e)]) for _, E in P3)} | {mark(f)} |")
    return o + ['']
W6 = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']; PBK = ['クロス前', '押し 1 回目', '押し 2 回目', '押し 3 回目以上']
out = ['# 9 通貨を同じマスで並べる（2 段目の後 keep2a、押しは案 D）', '',
       '数字は 2R・3R の届いた率 %（件数）。決めるのは 2R、3R は参考（12/30 決めた）。EURJPY・USDJPY・CADJPY・USDCAD・AUDJPY・GBPUSD・GBPJPY は CTDIR=1（調整TL の漏れを直した）で回している。', '',
       '全体：' + '　'.join(f'{n} {cell(E)}' for n, E in P3), '',
       '判定：その通貨の全体より 2R が 5 ポイント以上低い（高い）通貨の数。10 件以上ある通貨だけ数える。「弱 9/9」＝9 通貨とも弱い。', '']
out += table('前に弱かったマス（weak21）', [
    ('H4 3波 × 日足 1波', lambda e: wv(e, 'H4') == '3波' and wv(e, 'D1') == '1波'),
    ('H4 3波 × 押し 3 回目以上', lambda e: wv(e, 'H4') == '3波' and pb(e) == '押し 3 回目以上'),
    ('H1 4波 × 押し 2 回目', lambda e: wv(e, 'H1') == '4波' and pb(e) == '押し 2 回目'),
    ('H4 5波以上 × 押し 2 回目', lambda e: wv(e, 'H4') == '5波以上' and pb(e) == '押し 2 回目'),
    ('日足 5波以上 × H1 の TL だけ', lambda e: wv(e, 'D1') == '5波以上' and lt(e) == 'TL だけ（H1）'),
    ('H1 3波（全体）', lambda e: wv(e, 'H1') == '3波'),
    ('H1 3波 × 高値更新だけ', lambda e: wv(e, 'H1') == '3波' and e['rc']['newhi']),
    ('押し 2 回目 × 20 と 75 の開きが狭い', lambda e: pb(e) == '押し 2 回目' and gap(e) == '狭い（1 未満）')])
out += table('日足の波', [(w, lambda e, w=w: wv(e, 'D1') == w) for w in W6])
out += table('H4 の波', [(w, lambda e, w=w: wv(e, 'H4') == w) for w in W6])
out += table('押しの回数（案 D）', [(p, lambda e, p=p: pb(e) == p) for p in PBK])
out += table('H4 の波 × 押しの回数', [(f'{w} × {p}', lambda e, w=w, p=p: wv(e, 'H4') == w and pb(e) == p) for w in W6[:5] for p in PBK])
out += table('4波以降：1波の高値を割ったか × 3波の伸び率（3波 ÷ 1波）', [
    ('割った', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is True),
    ('割っていない', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is False),
    (f'割っていない × 伸び率 {R31} 未満', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is False and r31(e) is not None and r31(e) < R31),
    (f'割っていない × 伸び率 {R31} 以上', lambda e: wv(e, 'H4') in ('4波', '5波以上') and b1(e) is False and r31(e) is not None and r31(e) >= R31)])
out += table('日足 1波の中：4H のダウ × 1時間のダウ', [(f'4H {a}・1時間 {b}', lambda e, a=a, b=b: wv(e, 'D1') == '1波' and dw(e['h4']) == a and dw(e['h1']) == b) for a in ('自分の向き', '逆向き') for b in ('自分の向き', '逆向き')])
out += table('線の種類', [(k, lambda e, k=k: lt(e) == k) for k in ('TL だけ（H1）', 'TL だけ（H4・日足）', '水平線だけ', '水平線と TL')])
open(f'{ER}/results/gj21/cmp9.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
