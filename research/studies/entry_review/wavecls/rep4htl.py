"""1/2 あなた「上位足のトレンドラインにぶつかっている所で逆に入ろうとしている入りは弾いていいかも」: A2b（1/1 決め：入りの値段から入りの向きに 2R までに
その線があれば入らない）と同じ考えで、ページの自動の線（ptl_/ctl_）の H4・日足で、入りと逆に傾く線（買いなら下がる線）、入りまでに 2 点目が引けていて、入りの時にまだ割れていない線が、
入りの値段から入りの向きに 0〜xR にある入りを数える。読むだけ。"""
import json, runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4allw.py')
K, h4n, D, M, r, yr, ev = G['K'], G['h4n'], G['D'], G['M'], G['r'], G['yr'], G['ev']
SP = '/tmp/claude-0/s/784052288241/scratchpad/review/data/'; LN = {}
for s in {e['_s'] for e in K}:
    P = json.load(open(f'{SP}ptl_{s}.json')); Q = json.load(open(f'{SP}ctl_{s}.json')); LN[s] = {tf: P.get(tf, []) + Q.get(tf, []) for tf in ('H4', 'D1')}
def dist(e, tf):
    v, te, px, R = e['v'], e['te'], e['px'], e['R']; best = None
    for x in LN[e['_s']][tf]:
        if x[4] == x[2] or x[4] > te or v * (x[5] - x[3]) >= 0 or (x[7] and x[7] <= te): continue
        d = v * (x[3] + (x[5] - x[3]) * (te - x[2]) / (x[4] - x[2]) - px) / R
        if d >= -0.3 and (best is None or d < best): best = d
    return best
A = [e for e in K if h4n(e) in ('押し 4波', '押し 6波') and D(e) and M(e)]
B0 = [e for e in K if h4n(e) == '押し 4波']
def cell(L):
    if len(L) < 20: return f'（{len(L)} 件）'
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    return f"{r(L):.0f}%・{ev(L):+.2f}R（{len(L)}）前{r(h):.0f}・後{r(k):.0f}"
out = ['# 上位足の TL が入りの向きの先にある入り（1/2）', '', '線＝ページの自動の線（H4・日足）、入りと逆に傾く・入りの時に割れていない。距離＝入りの値段から線まで、入りの向き、R（損切り幅）。スプ込み 2R。', '',
       '| 線 | 線までの距離 | A（押し 4・6 波＋日足 1〜2 波＋H1 MA） | 土台（押し 4 波） |', '|---|---|---|---|']
for tf, nm in (('D1', '日足'), ('H4', 'H4'), ('both', '日足か H4')):
    f = (lambda e: min([d for d in (dist(e, 'D1'), dist(e, 'H4')) if d is not None], default=None)) if tf == 'both' else (lambda e, tf=tf: dist(e, tf))
    for a, b, t in ((-0.3, 1, '2R の手前 1R まで'), (1, 2, '1〜2R'), (-0.3, 2, '2R まで（A2b の決め）'), (2, 99, '2R より先'), (None, None, '線なし')):
        sel = (lambda e: f(e) is None) if a is None else (lambda e, a=a, b=b: f(e) is not None and a <= f(e) < b)
        out.append(f"| {nm} | {t} | {cell([e for e in A if sel(e)])} | {cell([e for e in B0 if sel(e)])} |")
open('results/rep4htl_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
# 2R までに線がある入りを切った後（一方向の切り）
cut = lambda e: min([d for d in (dist(e, 'D1'), dist(e, 'H4')) if d is not None], default=99) < 2
W4 = [e for e in K if h4n(e) == '押し 4波']; W46 = [e for e in K if h4n(e) in ('押し 4波', '押し 6波')]; W246 = [e for e in K if h4n(e) in ('押し 2波', '押し 4波', '押し 6波')]
def row(t, L):
    Y = collections.defaultdict(list)
    for e in L: Y[yr(e['te'])].append(e)
    h = [e for e in L if yr(e['te']) <= 2014]; k = [e for e in L if yr(e['te']) > 2014]
    ps = ' '.join(f"{s[:3]}{s[3:]}:{round(r(X))}" for s in sorted({e['_s'] for e in L}) for X in [[e for e in L if e['_s'] == s]] if len(X) >= 20)
    return f"| {t} | {len(L)} | {r(L):.1f}%・{ev(L):+.2f}R | {r(h):.0f} / {r(k):.0f}% | {sum(1 for y in Y if ev(Y[y]) > 0)} / {len(Y)} | {ps} |"
out2 = ['', '## 2R までに線がある入りを切った後', '', '| 組み合わせ | 件数 | 2R・1 回あたり | 前半 / 後半 | プラスの年 | 通貨ごと |', '|---|---|---|---|---|---|']
for nm, L in (('押し 4 波', W4), ('押し 4・6 波', W46), ('押し 2・4・6 波', W246)):
    for t, f in (('切りなし', lambda e: True), ('線で切る', lambda e: not cut(e)), ('線で切る＋D', lambda e: not cut(e) and D(e)), ('線で切る＋M', lambda e: not cut(e) and M(e)), ('線で切る＋D＋M', lambda e: not cut(e) and D(e) and M(e))):
        out2.append(row(f'{nm}・{t}', [e for e in L if f(e)]))
open('results/rep4htl_20270102.md', 'a').write('\n'.join(out2) + '\n'); print('\n'.join(out2))
