# 12/30 cmpsymR: あなた「今のユーロドル・AUDUSD に、3R・4R・5R の届いた率を足して、強い・弱いマスの表を見直す」→ results/aud21/cmpsymR.md（読むだけ、回し直しなし）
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
EU, AU = load('full21'), load('aud21')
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
    return '・'.join(f"{round(100*rr(g, n))}" for n in RS)
def evc(g):
    if not g: return '—'
    return '・'.join(f"{ev(g, n):+.2f}" for n in RS)
def mark1(f, n):   # 両方の通貨で、その通貨の全体より期待値が 0.2R 以上低い＝弱い、高い＝強い（10 件未満は件数少）
    s = []
    for E in (EU, AU):
        g = [e for e in E if f(e)]
        s.append(None if len(g) < 10 else ev(g, n) - ev(E, n))
    if None in s: return '少'
    return '弱' if all(x <= -0.2 for x in s) else '強' if all(x >= 0.2 for x in s) else '片' if any(abs(x) >= 0.2 for x in s) else '－'
def table(title, rows):
    o = [f'### {title}', '', '| マス | 件数 EU / AU | 届いた率 % EU（2・3・4・5R） | AU | 期待値 R EU（2・3・4・5R） | AU | 判定 2・3・4・5R |', '|---|---|---|---|---|---|---|']
    for name, f in rows:
        ge = [e for e in EU if f(e)]; ga = [e for e in AU if f(e)]
        o.append(f'| {name} | {len(ge)} / {len(ga)} | {cell(ge)} | {cell(ga)} | {evc(ge)} | {evc(ga)} | {"・".join(mark1(f, n) for n in RS)} |')
    return o + ['']
W6 = ['1波', '2波', '3波', '4波', '5波以上', '数えなし']; PBK = ['クロス前', '押し 1 回目', '押し 2 回目', '押し 3 回目以上']
out = ['# ユーロドルと AUDUSD を同じマスで並べる：2R〜5R（2 段目の後 keep2a、押しは案 D）', '',
       f'全体：ユーロドル {len(EU)} 件 届いた率 {cell(EU)}%・期待値 {evc(EU)}　AUDUSD {len(AU)} 件 届いた率 {cell(AU)}%・期待値 {evc(AU)}', '',
       '届いた＝損切りに当たる前に nR 伸びた。期待値＝nR で利確・届かなければ −1R とした目安。', '',
       '判定（各 R ごと）：その通貨の全体より期待値が 0.2R 以上高いのが両方なら「強」、低いのが両方なら「弱」、片方だけなら「片」、どちらも差が小さいなら「－」、10 件未満は「少」。', '']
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
open(f'{ER}/results/aud21/cmpsymR.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
