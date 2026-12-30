# 12/30 review9d: あなた「この辺の条件を入れる入れないで通貨を見てみたい。特徴的な通貨、明らかな外れ値みたいな悪いやつある？」→ results/gj21/review9d.md（読むだけ）
#  ◎と、review9c の切る条件を重ねた各段で、通貨ごとの 2R・件数・1 件あたり R。外れ値＝その段の 9 通貨合わせた率から、たまたまの幅（2×√(p(1−p)/n)）より外れた通貨。
import json, math
ER = '/home/user/trade-app/research/studies/entry_review'
_s = open(f'{ER}/wavecls/review9c.py').read().split("tr = lambda g")[0]; exec(_s)
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
CF = dict(CUTS)
STEPS = [('◎', []), ('−いきなりダブル', ['M15 TL 抜けなしのダブル（いきなりダブル）']),
         ('−クロス前か押し1回目', ['クロス前か押し 1 回目']),
         ('−クロス前か押し1回目 −75の近く −いきなりダブル', ['クロス前か押し 1 回目', '75 から 0.5ATR 未満', 'M15 TL 抜けなしのダブル（いきなりダブル）']),
         ('＋伸び切りも切る', ['クロス前か押し 1 回目', '75 から 0.5ATR 未満', 'M15 TL 抜けなしのダブル（いきなりダブル）', '段階：伸び切り'])]
M = {nm: [e for e in E if MARU(e)] for nm, E in P3}
o = ['# 切る条件を入れる・入れないで、通貨ごとに見る（◎、2 段目の後 keep2a）', '',
     '数字は 2R の率・件数・1 件あたり R（2R で +2、届かなければ −1 の目安）。**太字**＝その段の 9 通貨合わせた率から、たまたまの幅を超えて外れた通貨（↑上・↓下）。', '']
nms = [nm for nm, _ in P3]
o += ['| 段 | 9 通貨 | ' + ' | '.join(nms) + ' |', '|---|---|' + '---|' * len(nms)]
for st, cs in STEPS:
    keep = {nm: [e for e in g if not any(CF[c](e) for c in cs)] for nm, g in M.items()}; A = [e for g in keep.values() for e in g]; p = r2(A)
    cells = []
    for nm in nms:
        g = keep[nm]
        if not g: cells.append('—'); continue
        q = r2(g); w = 2 * math.sqrt(p * (1 - p) / len(g)); t = f"{100*q:.0f}%（{len(g)}）{tr(g)/len(g):+.2f}"
        cells.append(f'**{t} ↑**' if q > p + w else f'**{t} ↓**' if q < p - w else t)
    o.append(f"| {st} | {100*p:.0f}%（{len(A)}）{tr(A)/len(A):+.2f} | " + ' | '.join(cells) + ' |')
o += ['', '## 切る所（外れる所）の 2R を通貨ごとに', '', '外れる所の率が 33% 未満なら、その通貨では切ると得。', '', '| 切る条件 | 9 通貨 | ' + ' | '.join(nms) + ' |', '|---|---|' + '---|' * len(nms)]
for c in ('M15 TL 抜けなしのダブル（いきなりダブル）', 'クロス前か押し 1 回目', '75 から 0.5ATR 未満', '段階：伸び切り', 'H1 の MA の間', '推進TL H4 が根拠'):
    out = {nm: [e for e in g if CF[c](e)] for nm, g in M.items()}; A = [e for g in out.values() for e in g]
    o.append(f"| {c} | {100*r2(A):.0f}%（{len(A)}） | " + ' | '.join((f"{100*r2(g):.0f}%（{len(g)}）" if g else '—') for g in out.values()) + ' |')
o += ['', '## 年ごとの◎（通貨ごと、2R の率・件数）：悪い通貨は、ずっと悪いのか、一時期だけ悪いのか', '', '| 通貨 | 2004〜2008 | 2009〜2013 | 2014〜2018 | 2019〜2026 |', '|---|---|---|---|---|']
for nm, g in M.items():
    row = []
    for a, b in ((2004, 2008), (2009, 2013), (2014, 2018), (2019, 2026)):
        x = [e for e in g if a <= e['yr'] <= b]; row.append(f"{100*r2(x):.0f}%（{len(x)}）" if x else '—')
    o.append(f'| {nm} | ' + ' | '.join(row) + ' |')
open(f'{ER}/results/gj21/review9d.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
