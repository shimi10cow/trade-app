# 1/1 review62: あなた「（24 件を）修正した。感覚的には 12 時間未満じゃなくて、もう少し短くてもいい。距離だけじゃなくて、2 点の間でどれだけ大きな山（値幅）が動いているかも大事。言語化できるか考えて」
#  → results/eu21c/review62.md（読むだけ）。H1 の推進 TL ごとに 時間・山（wavecls/tlamp.py：2 点の間の一番高い高値 − 高い方の点、売りは逆、H1 ATR と ATR4 で割る）。
#  ① 24 件の答えと並べる ② 枝の全部の入りで、一番弱い H1 TL（時間・山）ごとの成績。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review61.py').read().split("o = ['# ① H1 の TL")[0]
exec(src)
sys.path.insert(0, f'{ER}/wavecls'); from tlamp import amp
SY = lambda e: 'EURUSD' if e['_s'] == 'ユーロドル' else e['_s']
ANS = {}
for l in open(f'{ER}/db/whynot_20270101a.jsonl'):
    x = json.loads(l)
    if '-T12-' in x['id']: ANS[x['id']] = (x['data'].get('note') or '').strip()
SEL = json.load(open(f'{ER}/results/sel_tl12_20270101.json'))
def tls(e): return [(x,) + amp(SY(e), x, e['v']) for x in e['_gx1'] if 'p1' in x and x['k'].endswith('H1')]
o = ['# H1 の TL：2 点の間の時間と、2 点の間の山の大きさ', '', '山＝2 点の間で一番離れた所（買いの線なら 2 点の間の一番高い高値 − 高い方の点、売りの線は逆）。H1 ATR（14）と ATR4 で割る。', '', '## ① 見てもらった 24 件', '', '| 入り | 組 | あなた | 時間 | 山（H1 ATR） | 山（ATR4） | A2 |', '|---|---|---|---|---|---|---|']
M6 = [e for e in L2 if e['_s'] in NOW6 and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
R = []
for e in M6:
    k = f"{e['te']},{e['v']}"; s = SEL.get(SY(e), {}).get(k)
    if not s: continue
    i = f"{SY(e)}-B{s[0][1]}-T12-{pd.Timestamp(int(e['t0']) * 60, unit='s').strftime('%Y-%m-%d-%H%M')}"
    t = min(tls(e), key=lambda z: z[1]); R.append((i, s[0][:2], ANS.get(i, '（答えなし）'), t[1], t[2], t[3], e['r2']))
for r in sorted(R, key=lambda r: r[3]): o.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:.0f} 時間 | {r[4]:.1f} | {r[5]:.2f} | {r[6]:+.1f} |" if r[6] is not None else f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:.0f} 時間 | {r[4]:.1f} | {r[5]:.2f} | — |")
def row(t, g):
    s = st(g); return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — |"
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    T = [(e, min(tls(e), key=lambda z: z[2])) for e in M if tls(e)]
    o += ['', f'## ② {lab}：根拠に H1 TL がある入り（{len(T)} 件）、山が一番小さい H1 TL で分ける', '', '| 山（H1 ATR） | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|']
    for a, b in ((0, 1.5), (1.5, 2.5), (2.5, 4), (4, 6), (6, 99)): o.append(row(f'{a}〜{b if b < 99 else ""}', [e for e, z in T if a <= z[2] < b]))
    o += ['', '| 時間 × 山（H1 ATR） | 山 2.5 未満 | 山 2.5〜4 | 山 4 以上 |', '|---|---|---|---|']
    for a, b in ((0, 8), (8, 12), (12, 24), (24, 48), (48, 10 ** 6)):
        cells = []
        for c, d in ((0, 2.5), (2.5, 4), (4, 99)):
            g = [e for e, z in T if a <= z[1] < b and c <= z[2] < d]; s = st(g); cells.append(f"{len(g)}・{s[2]:+.2f}" if s else '—')
        o.append(f"| {a}〜{b if b < 10 ** 6 else ''} 時間 | " + ' | '.join(cells) + ' |')
open(f'{ER}/results/eu21c/review62.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
