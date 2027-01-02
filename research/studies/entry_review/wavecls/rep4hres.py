"""1/2 あなた「TL の切りの水平線版：入りの少し先に水平線の抵抗がある時は入らない、が効くか」: 記録 rx.res（RECX、cand_v7 _recx）を使う。
hz＝入りの向きの先で一番近い逆向きの水平線（砦・前の高値・出入口・2回止まった）、h4hi＝まだ抜けていない H4 のダウの高値（売りは安値）の今と 1 つ前（近い方）。距離は R。
決めた切り（土台の切り＋線の切り 2R＋日足の奇数 5 以上・偶数 10 以上）の後で、H4 押し 2・4・6 波。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4grid.py')
K, h4n, c = G['K'], G['h4n'], G['c']
res = lambda e: ((e.get('rx') or {}).get('res') or {})
hz = lambda e: (res(e).get('hz') or {}).get('Rx')
hi = lambda e: min([x['Rx'] for x in res(e).get('h4hi') or [] if x.get('Rx') is not None], default=None)
both = lambda e: min([x for x in (hz(e), hi(e)) if x is not None], default=None)
WS = ['押し 4波', '押し 2波', '押し 6波']
out = ['# 入りの先の水平線の抵抗（決めた切りの後、11 通貨、1/2）', '', '距離＝入りの値段から入りの向きに、一番近い抵抗まで（R）。セル＝スプ込み 2R（件数）前半/後半。', '',
       f"記録あり：{sum(1 for e in K if res(e))}/{len(K)} 件", '']
BD = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 5), (5, 999)]
for nm, f in (('水平線（砦・前の高値・出入口・2回止まった）', hz), ('H4 のダウの高値（売りは安値）、まだ抜けていない', hi), ('どちらか近い方', both)):
    out += [f'## {nm}', '', '| 距離 | ' + ' | '.join(f'H4 {w}' for w in WS) + ' |', '|---' * 4 + '|']
    for a, b in BD:
        out.append(f"| {a}〜{b if b < 999 else ''}R | " + ' | '.join(c([e for e in K if h4n(e) == w and f(e) is not None and a <= f(e) < b]) for w in WS) + ' |')
    out.append('| なし | ' + ' | '.join(c([e for e in K if h4n(e) == w and f(e) is None]) for w in WS) + ' |')
    for x in (1, 2, 3):
        out.append(f'| **{x}R までを切った後** | ' + ' | '.join(c([e for e in K if h4n(e) == w and not (f(e) is not None and f(e) < x)]) for w in WS) + ' |')
    out.append('| 切りなし | ' + ' | '.join(c([e for e in K if h4n(e) == w]) for w in WS) + ' |'); out.append('')
open('results/rep4hres_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
