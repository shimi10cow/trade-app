# 12/31 review38: あなた「（GBPUSD の悪いトレードの書き込み）そもそも入りたい所じゃないものを切っていく」→ 私「3 つの理由を枝の中で数字にして測りますか？」→ あなた「はい」。
#  → results/eu21c/review38.md（読むだけ）。物差し＝A2 の R（exit1.json）。主は 6 通貨の枝、確かめに 10 通貨の枝。
#  ① 逆の動きが強すぎる：imp12（触れる前 12 時間で線に向かって動いた幅、ATR4）・fast2（その中の一番速い 2 時間）・er12（まっすぐ度）・brk（触れてから入るまでに線を越えた深さ）・pre24（触れる前 24 時間に線を越えていた深さ）
#  ② 伸びた所で H1 の TL だけ：根拠が H1 の TL だけ × runw（H4 の押し・戻りの点からの進み、ATR4）・hs.run（H1 のクロスからの走り、ATR）・d1run（日足の進み）
#  ③ 入りが遅い：tw（触れてから入るまでの時間）・far（入る値段と押しの先の差、ATR4）
#  それぞれ 6 通貨の枝で 5 等分（同じ件数ずつ）。1 件あたり R の誤差の幅は 1 つの組（約 200 件）で ±0.13 くらい。
import sys, json, numpy as np; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('AUDUSD', 'au21c'), ", "").replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]"))
n4 = lambda e: own(e, 'H4').get('n') or 0
X = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
B10 = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
for e in B10: e['r2'] = X[(e['_s'], e['te'], e['v'])]
SIX = ('AUDJPY', 'GBPJPY', 'ユーロドル', 'CADJPY', 'EURJPY', 'USDCHF'); B6 = [e for e in B10 if e['_s'] in SIX]
tlh1 = lambda e: all(k.startswith('推進TL') and k.endswith('H1') for k in e['kinds'])
F = [('①', 'imp12 触れる前 12 時間の動き（ATR4）', lambda e: e['f'].get('imp12')), ('①', 'fast2 一番速い 2 時間（ATR4）', lambda e: e['f'].get('fast2')),
     ('①', 'er12 まっすぐ度（1 ＝まっすぐ）', lambda e: e['f'].get('er12')), ('①', 'brk 触れてから入るまでに線を越えた深さ（ATR4）', lambda e: e['f'].get('brk')),
     ('①', 'pre24 触れる前 24 時間に線を越えていた深さ（ATR4）', lambda e: e['f'].get('pre24')),
     ('②', 'runw H4 の点からの進み（ATR4）', lambda e: e['runw']), ('②', 'H1 のクロスからの走り（ATR）', lambda e: e['hs'].get('run')), ('②', 'd1run 日足の進み', lambda e: e['d1run']),
     ('②', 'H1 の TL だけ：runw', lambda e: e['runw'] if tlh1(e) else None), ('②', 'H1 の TL だけ：H1 の走り', lambda e: e['hs'].get('run') if tlh1(e) else None),
     ('③', 'tw 触れてから入るまで（時間）', lambda e: e['f'].get('tw')), ('③', 'far 入る値段と押しの先の差（ATR4）', lambda e: e['far'])]
PR6 = sorted(SIX)
def row(g, B):
    r = [e['r2'] for e in g]; a = [e['r2'] for e in g if e['yr'] <= 2014]; b = [e['r2'] for e in g if e['yr'] > 2014]
    pb = {p: np.mean([e['r2'] for e in B if e['_s'] == p]) for p in PR6}; dn = cnt = 0
    for p in PR6:
        x = [e['r2'] for e in g if e['_s'] == p]
        if len(x) >= 5: cnt += 1; dn += np.mean(x) < pb[p]
    return f"{len(g)} | {np.mean(r):+.2f} | {sum(r):+.0f} | {np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f} | {dn}/{cnt}"
o = ['# 入りたくない 3 つの理由を数字で（物差し A2、6 通貨の枝）', '',
     f"6 通貨の枝：{len(B6)} 件・1 件あたり {np.mean([e['r2'] for e in B6]):+.3f}R・合計 {sum(e['r2'] for e in B6):+.0f}R。10 通貨の枝：{len(B10)} 件・{np.mean([e['r2'] for e in B10]):+.3f}R。",
     '', '1 つの組（約 200 件）の 1 件あたり R には ±0.13 くらいの誤差の幅がある。', '']
for grp, nm, f in F:
    g6 = [e for e in B6 if f(e) is not None]
    if len(g6) < 50: continue
    q = np.quantile([f(e) for e in g6], [0.2, 0.4, 0.6, 0.8])
    o += [f'## {grp} {nm}（{len(g6)} 件）', '', '| 組 | 範囲 | 件数 | 1 件あたり R | 合計 R | 前半・後半 | 枝より低い通貨 | 10 通貨の 1 件あたり R（件数） |', '|---|---|---|---|---|---|---|---|']
    ed = [-1e9] + list(q) + [1e9]
    for i in range(5):
        lo, hi = ed[i], ed[i + 1]; g = [e for e in g6 if lo < f(e) <= hi] if i else [e for e in g6 if f(e) <= hi]
        g10 = [e for e in B10 if f(e) is not None and (lo < f(e) <= hi if i else f(e) <= hi)]
        rng = (f'{lo:.2f} より上 〜 ' if i else '〜 ') + (f'{hi:.2f}' if i < 4 else '上')
        if i == 4: rng = f'{lo:.2f} より上'
        o.append(f"| {i+1} | {rng} | {row(g, B6) if g else '0 | | | | '} | {np.mean([e['r2'] for e in g10]):+.2f}（{len(g10)}） |")
    o.append('')
open(f'{ER}/results/eu21c/review38.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
