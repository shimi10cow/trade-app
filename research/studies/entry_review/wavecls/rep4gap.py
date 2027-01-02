"""1/2 あなた「乖離で言うなら、水平線からの乖離かトレンドラインからの乖離で見るべき。根拠別に出して。特に H1 の TL だけの入りで、波が走った後だいぶ遅れて入っているものは効いていないはず」:
H4 押し 4 波・H1 の 7 波以上を外した入りを、根拠ごとに、入りの値段と触れた線（水平線・TL）の離れ（H4 ATR、lv＝触れた線の値段）で分ける。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ct.py')
K, r, yr = G['K'], G['r'], G['yr']
f = lambda L: f"{round(r(L))}%" if len(L) >= 30 else (f"（{round(r(L))}%）" if L else '—')
def basis(e):
    ks = e.get('kinds') or []; tl = sorted({k.split()[-1] for k in ks if k.startswith(('推進TL', '調整TL'))}); hz = [k for k in ks if not k.startswith(('推進TL', '調整TL'))]
    if hz and tl: return '水平線 ＋ TL'
    if hz: return '水平線だけ'
    if len(tl) == 1: return f'TL {tl[0]} だけ'
    return 'TL 2 つ以上'
gap = lambda e: e['v'] * (e['px'] - e['lv']) / e['a4'] if e.get('lv') and e.get('a4') else None
BIN = [(-9, 0.6, '0.6 未満'), (0.6, 0.8, '0.6〜0.8'), (0.8, 1.0, '0.8〜1.0'), (1.0, 1.3, '1.0〜1.3'), (1.3, 1.7, '1.3〜1.7'), (1.7, 99, '1.7 以上')]
out = ['# H4 押し 4 波：根拠ごとに、触れた線からの離れ（11 通貨、1/2）', '', f'{len(K)} 件（H1 の 7 波以上は外した）。離れ＝入りの値段 − 触れた線の値段（入りの向き、H4 ATR）。スプ込み 2R、（　）は 30 件未満。', '']
for b in ('水平線だけ', 'TL H1 だけ', 'TL H4 だけ', 'TL D1 だけ', 'TL 2 つ以上', '水平線 ＋ TL'):
    L = [e for e in K if basis(e) == b and gap(e) is not None]
    out += [f'## {b}（{len(L)} 件・{f(L)}）', '', '| 離れ（H4 ATR） | 入り | 2R | 前半〜2014 | 後半 2015〜 |', '|---|---|---|---|---|']
    for a, c, t in BIN:
        X = [e for e in L if a <= gap(e) < c]
        out.append(f"| {t} | {len(X)} | {f(X)} | {f([e for e in X if yr(e['te']) <= 2014])} | {f([e for e in X if yr(e['te']) > 2014])} |")
    out.append('')
open('results/rep4gap_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
