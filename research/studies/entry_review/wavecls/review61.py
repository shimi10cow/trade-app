# 1/1 review61: あなた「その方向性で 1 番（H1 の TL の 2 点が近すぎる）からやっていこう」→ results/eu21c/review61.md（読むだけ）。
#  根拠（触れた後に届いた線も入れた _gx1）から、2 点の間が X 時間未満の H1 の推進 TL を外す。外した後に根拠が残らない入りは消える。残る入りはそのまま。
#  枝（押し 2 回目以上）、カット 1・2 の後、A2。H1 の数えで切る前（今の数え・切らない）。参考に H4 の TL の 2 点の間も。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review59.py').read().split("o = ['# H1 の数え 3 つ")[0]
exec(src)
hsp = lambda x: (x['t2'] - x['t1']) / 60
short = lambda e, X: [x for x in e['_gx1'] if 'p1' in x and x['k'].endswith('H1') and hsp(x) < X]
gone = lambda e, X: bool(short(e, X)) and len(short(e, X)) == len(e['_gx1'])
def row(t, g):
    s = st(g); a = [e['r2'] for e in g if e['r2'] is not None and e['yr'] <= 2014]; b = [e['r2'] for e in g if e['r2'] is not None and e['yr'] > 2014]
    return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — | — |"
o = ['# ① H1 の TL の 2 点が近すぎる（枝、カット 1・2 の後、A2、H1 の数えでは切らない）', '', '2 点の間＝TL の 1 点目から 2 点目までの時間。外すと、その線は根拠にならない。根拠がその線だけの入りは消え、他の根拠がある入りは残る。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    o += [f'## {lab}', '', '| 外す H1 TL | 消える入り | 2R | 合計 R | 1 件 | 前半・後半 | DD | PF |', '|---|---|---|---|---|---|---|---|']
    for X in (6, 12, 18, 24, 36, 48): o.append(row(f'{X} 時間未満（消える入り）', [e for e in M if gone(e, X)]))
    o += ['', '| 残った入り | 件数 | 2R | 合計 R | 1 件 | 前半・後半 | DD | PF |', '|---|---|---|---|---|---|---|---|', row('今（外さない）', M)]
    for X in (6, 12, 18, 24, 36, 48): o.append(row(f'{X} 時間未満を外す', [e for e in M if not gone(e, X)]))
    o += ['', f'参考：根拠に近い H1 TL（12 時間未満）があるが、他の根拠もあって残る入り {sum(bool(short(e, 12)) and not gone(e, 12) for e in M)} 件。', '']
    for tf, lim in (('H1', (6, 12, 24, 48, 96)), ('H4', (24, 48, 96, 192, 384))):
        L = [(e, min(hsp(x) for x in e['_gx1'] if 'p1' in x and x['k'].endswith(tf))) for e in M if any('p1' in x and x['k'].endswith(tf) for x in e['_gx1'])]
        o += [f'### 参考：根拠に {tf} の TL がある入り、一番近い 2 点の間ごと（{len(L)} 件）', '', '| 2 点の間 | 件数 | 2R | 合計 R | 1 件 | 前半・後半 | DD | PF |', '|---|---|---|---|---|---|---|---|']
        b = (0,) + lim + (10 ** 9,)
        for a, c in zip(b, b[1:]): o.append(row(f'{a}〜{c if c < 10 ** 9 else ""} 時間', [e for e, h in L if a <= h < c]))
        o.append('')
open(f'{ER}/results/eu21c/review61.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
