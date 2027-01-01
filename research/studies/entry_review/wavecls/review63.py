# 1/1 review63: あなた「横軸（時間）でまず 8 時間以内で切る。8 時間以上でも山が小さい（1.5 ATR・1 くらい？）のはどうか。見てほしいやつを上げてほしい」
#  → results/eu21c/review63.md（読むだけ）・選び results/sel_tlamp_20270101.json。根拠の H1 TL を「8 時間未満」または「山 < X（H1 ATR）」で外し、根拠が残らない入りは消える。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review62.py').read().split("o = ['# H1 の TL：")[0]
exec(src)
def bad(e, x, X): t, h, a, _ = x; return h < 8 or a < X
def tl1(e): return [z for z in tls(e)]
def gone2(e, X):
    z = tl1(e); return bool(z) and all(bad(e, q, X) for q in z) and len(z) == len(e['_gx1'])
def row(t, g):
    s = st(g); return f"| {t} | {len(g)} | {p2(g):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} |" if s else f"| {t} | {len(g)} | — | — | — | — | — |"
o = ['# H1 TL：8 時間未満を外す＋8 時間以上でも山が小さい線を外す（枝、カット 1・2 の後、A2）', '', '山＝2 点の間で線から一番離れた値幅 ÷ H1 ATR。外した線しか根拠がない入りは消える。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 10 通貨（AUDUSD を除く）', lambda e: e['_s'] != 'AUDUSD')):
    M = [e for e in L2 if f(e) and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
    o += [f'## {lab}', '', '| 外す | 消える入り | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|']
    o.append(row('8 時間未満だけ（消える入り）', [e for e in M if gone2(e, 0)]))
    for X in (1.0, 1.5, 2.0): o.append(row(f'8 時間未満＋山 {X} 未満（消える入り）', [e for e in M if gone2(e, X)]))
    for X in (1.0, 1.5, 2.0): o.append(row(f'  うち 8 時間以上で山 {X} 未満だけで消える入り', [e for e in M if gone2(e, X) and not gone2(e, 0)]))
    o += ['', '| 残った入り | 件数 | 2R | 合計 R | 1 件 | DD | PF |', '|---|---|---|---|---|---|---|', row('今（外さない）', M), row('8 時間未満を外す', [e for e in M if not gone2(e, 0)])]
    for X in (1.0, 1.5, 2.0): o.append(row(f'8 時間未満＋山 {X} 未満を外す', [e for e in M if not gone2(e, X)]))
    o.append('')
M6 = [e for e in L2 if e['_s'] in NOW6 and e['ma'].get('x') and keep(e, '1') and e['pbn'] >= 2]
import collections; out = collections.defaultdict(dict)
for e in M6:
    if gone2(e, 2.0) and not gone2(e, 0):
        z = min(tls(e), key=lambda q: q[2]); g = 'D1 山 1.5 未満（消える）' if gone2(e, 1.5) else 'D2 山 1.5〜2（消える）'
        out[SY(e)][f"{e['te']},{e['v']}"] = [g, z[1], z[2]]
json.dump(out, open(f'{ER}/results/sel_tlamp_20270101.json', 'w'), ensure_ascii=False)
o.append('見てほしい所（6 通貨、8 時間以上で山が小さくて消える入り）：' + '・'.join(f"{p} {len(v)}" for p, v in out.items()) + '、' + '・'.join(f"{k} {n}" for k, n in collections.Counter(x[0] for v in out.values() for x in v.values()).items()))
open(f'{ER}/results/eu21c/review63.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
