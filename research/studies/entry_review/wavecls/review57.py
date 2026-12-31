# 12/31 review57: あなた「押し 2 回目以上で H1 4 波を切るはいい。4 以上の偶数（6・8…）ならどうなるかも。何波以上は切る（例：9 波以上）も模索して」
#  → results/eu21c/review57.md（読むだけ）。枝（押し 2 回目以上）、カット 1・2 の後、A2。H1 の波＝own(e,'H1')['n']（そのままの数）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review55.py').read().split("o = ['# H1 の押しの回数")[0]
exec(src)
n1 = lambda e: own(e, 'H1').get('n')
def line(nm, g, base):
    s = st(g); h = lambda x: f"{p2(x):.0f}%" if x else '—'
    a = [e['r2'] for e in g if e['r2'] is not None and e['yr'] <= 2014]; b = [e['r2'] for e in g if e['r2'] is not None and e['yr'] > 2014]
    return f"| {nm} | {len(g)} | {h(g)} | {s[1]:+.0f}R | {s[2]:+.2f} | {np.mean(a) if a else 0:+.2f}・{np.mean(b) if b else 0:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {nm} | {len(g)} | — | — | — | — | — | — |"
o = ['# 枝の H1 の波の数（押し 2 回目以上、カット 1・2 の後、A2）', '', 'H1 の波＝H1 の自分の向きの波の数（そのまま）。数えなし＝H1 の波を数えられなかった入り。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    o += [f'## {lab}：H1 の波 1 つずつ', '', '| H1 の波 | 件数 | 2R | 合計 R | 1 件 | 前半・後半 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
    for k in list(range(1, 11)):
        o.append(line(f'{k} 波', [e for e in M if n1(e) == k], M))
    o.append(line('11 波以上', [e for e in M if (n1(e) or 0) >= 11], M)); o.append(line('数えなし', [e for e in M if n1(e) is None], M))
    o.append(line('（偶数 4 以上まとめ）', [e for e in M if n1(e) and n1(e) >= 4 and n1(e) % 2 == 0], M)); o.append(line('（奇数 5 以上まとめ）', [e for e in M if n1(e) and n1(e) >= 5 and n1(e) % 2], M))
    o += ['', f'## {lab}：切り方を比べる（残った入りの成績）', '', '| 切り方 | 件数 | 2R | 合計 R | 1 件 | 前半・後半 1 件 | DD | PF |', '|---|---|---|---|---|---|---|---|']
    ev = lambda e: n1(e) is not None and n1(e) >= 4 and n1(e) % 2 == 0
    V = [('今（切らない）', lambda e: True), ('4 波だけ切る', lambda e: n1(e) != 4), ('偶数 4 以上を切る', lambda e: not ev(e))]
    V += [(f'{k} 波以上を切る', lambda e, k=k: (n1(e) or 0) < k) for k in (5, 7, 9, 11)]
    V += [(f'4 波 ＋ {k} 波以上を切る', lambda e, k=k: n1(e) != 4 and (n1(e) or 0) < k) for k in (7, 9, 11)]
    V += [(f'偶数 4 以上 ＋ {k} 波以上を切る', lambda e, k=k: not ev(e) and (n1(e) or 0) < k) for k in (7, 9, 11)]
    for nm, c in V: o.append(line(nm, [e for e in M if c(e)], M))
    o.append('')
open(f'{ER}/results/eu21c/review57.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
