"""1/2 あなた「H1 の調整 TL が引けているものはマスト、引けていないものはそのまま入るべきか、データを出して」: H4 押し 4 波（H1 の 7 波以上は外す、1/2 の決め）の入りを
l3（CT1NEW：H1 の調整 TL＝新しい引き方、line3）で分ける：線なし／線あり・入りまでに割れた／線あり・入りの時まだ割れていない。x＝入りの M15 の終値が線をどれだけ越えたか（H1 ATR）。
今の入りの決まりでは H1 の調整 TL は待っていない（止めているのは H4 の調整 TL だけ）。なので「割れていない」入りは、マストにすると消える入り。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4w.py')
L4, r, yr, S = G['L4'], G['r'], G['yr'], G['S']
n = lambda e: (((e.get('lab') or {}).get('H1') or {}).get('own') or {}).get('n')
K = [e for e in L4 if not (n(e) and n(e) >= 7)]
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else (f"（{round(r(L))}%）" if L else '—')
def g(e):
    l = e.get('l3') or {}
    return None if l.get('has') is None else ('線なし' if not l['has'] else ('線あり・入りまでに割れた' if l.get('brok') else '線あり・入りの時まだ割れていない'))
D = collections.defaultdict(list)
for e in K:
    if g(e): D[g(e)].append(e)
out = ['# H4 押し 4 波：H1 の調整 TL（11 通貨、1/2）', '', f'H4 押し 4 波・H1 の 7 波以上を外した {len(K)} 件。スプ込み 2R。', '', '| H1 の調整 TL | 入り | 2R | 前半〜2014 | 後半 2015〜 | 通貨ごと（良い / 悪い：3 ポイント以上） |', '|---|---|---|---|---|---|']
for k in ('線なし', '線あり・入りまでに割れた', '線あり・入りの時まだ割れていない'):
    L = D[k]; up = dn = 0
    for s in S:
        X = [e for e in L if e['_s'] == s]; B = [e for e in K if e['_s'] == s]
        if len(X) >= 30: d = r(X) - r(B); up += d >= 3; dn += d <= -3
    out.append(f"| {k} | {len(L)} | {f(L)} | {f([e for e in L if yr(e['te']) <= 2014])} | {f([e for e in L if yr(e['te']) > 2014])} | {up} / {dn} |")
M = D['線なし'] + D['線あり・入りまでに割れた']
out += ['', f"マストにした時（割れていない入りを消す）：{len(M)} 件・{f(M)}（今 {len(K)} 件・{f(K)}）", '', '## 割れた入りの越え幅（入りの M15 の終値が線をどれだけ越えたか、H1 ATR）', '', '| 越え幅 | 入り | 2R |', '|---|---|---|']
B = D['線あり・入りまでに割れた']
for a, b, t in ((-99, 0, '0 未満（割れた後、線の内側に戻っている）'), (0, 0.3, '0〜0.3'), (0.3, 0.7, '0.3〜0.7'), (0.7, 1.5, '0.7〜1.5'), (1.5, 99, '1.5 以上')):
    L = [e for e in B if e['l3'].get('x') is not None and a <= e['l3']['x'] < b]
    out.append(f"| {t} | {len(L)} | {f(L)} |")
U = D['線あり・入りの時まだ割れていない']
out += ['', '## まだ割れていない入りの、線までの距離（マイナス＝線の手前、H1 ATR）', '', '| 線まで | 入り | 2R |', '|---|---|---|']
for a, b, t in ((-0.3, 99, '0.3 以内（すぐ手前）'), (-1, -0.3, '0.3〜1'), (-99, -1, '1 より遠い')):
    L = [e for e in U if e['l3'].get('x') is not None and a <= e['l3']['x'] < b]
    out.append(f"| {t} | {len(L)} | {f(L)} |")
open('results/rep4ct_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
