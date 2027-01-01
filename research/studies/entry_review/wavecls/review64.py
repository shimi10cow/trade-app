# 1/1 review64: あなた「4 波以降の点だけで作った H1 の TL はあまり効かない気がする。今の数えで、直近分かる所だけでいい」→ results/eu21c/review64.md（読むだけ）。
#  wavecls/tlwave.py（2021 年以降・6 通貨・今の数え）で、根拠の H1 TL の 1 点目・2 点目がどの波の点かを付けた。入りは一番早い 1 点目の線で分ける。枝・カット 1・2 の後・A2。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review62.py').read().split("o = ['# H1 の TL：")[0]
exec(src)
import re
DR = dict(ユーロドル='eu21c', AUDJPY='aj21', GBPJPY='gj21', CADJPY='cj21', EURJPY='ej21', USDCHF='uf21')
TW = {s: json.load(open(f'{ER}/results/{d}/tlwave.json')) for s, d in DR.items()}
def pos(s):
    s = re.sub('（.*?）', '', s)
    if s.startswith('前'): return -1
    a = s.split('〜')[0]; n = 0 if a == '起点' else int(a)
    return n + (0.5 if '〜' in s else 0)
def cls(p): return '前の線（今の起点より前の点）' if p < 0 else '起点〜2 波' if p <= 2 else '2 波〜4 波（4 波の押しの点まで）' if p <= 4 else '4 波より後'
def row(t, g):
    s = st(g); return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — |"
M = [e for e in L2 if e['_s'] in NOW6 and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2 and e['yr'] >= 2021]
X = []
for e in M:
    x = TW[e['_s']].get(f"{e['te']},{e['v']}")
    if x and x['tl']: X.append((e, min(pos(l['a']) for l in x['tl']), x))
o = ['# H1 TL の 1 点目が H1 のどの波の点か（今の数え、2021 年以降、6 通貨、枝、カット 1・2 の後、A2）', '', '1 点目が「a〜b の間」の時は a の波の中とみる（例：4〜5 の間 → 4 波より後）。入りに H1 TL が何本かある時は、一番早い 1 点目の線で分ける。', '',
     f'枝の入り {len(M)} 件のうち、根拠に H1 TL がある入り {len(X)} 件。', '', '| 1 点目 | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|']
for c in ('前の線（今の起点より前の点）', '起点〜2 波', '2 波〜4 波（4 波の押しの点まで）', '4 波より後'): o.append(row(c, [e for e, p, _ in X if cls(p) == c]))
o += ['', '## 4 波より後の線だけの入り', '', '| 通貨 | 入り | 売買 | H1 の印 | H1 TL の 2 点 | A2 |', '|---|---|---|---|---|---|']
d = lambda t: pd.Timestamp(t * 60, unit='s').strftime('%m-%d %H:%M')
for e, p, x in sorted([z for z in X if cls(z[1]) == '4 波より後'], key=lambda z: z[0]['te']):
    o.append(f"| {e['_s']} | {pd.Timestamp(int(e['t0']) * 60, unit='s'):%Y-%m-%d %H:%M} | {'買い' if e['v'] > 0 else '売り'} | {' '.join(m['txt'] + ' ' + d(m['t']) for m in x['w'])} | {'・'.join(l['a'] + ' → ' + l['b'] for l in x['tl'])} | {e['r2']:+.1f} |" if e['r2'] is not None else '')
open(f'{ER}/results/eu21c/review64.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
