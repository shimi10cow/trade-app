"""1/2 あなた「全体で出しても本来見たいところが見えない。H4 の波ごとに見ていくのはどう？」: rep11 の 11 通貨を H4 の波ごとに分け、
その中で旗（H1・H4・日足のダウの向き、TL の時間足のダウ）の同じ／逆を比べる。スプ込み 2R。前半（〜2014）・後半（2015〜）も。読むだけ。"""
import json, collections, datetime, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep11.py')
ALL, h4n, tld = G['ALL'], G['h4n'], G['tld']
yr = lambda t: datetime.datetime.fromtimestamp(t * 60, datetime.UTC).year
W = [f'押し {n}波' for n in (2, 4, 6)] + ['押し 8波以上'] + [f'推進 {n}波' for n in (1, 3, 5, 7)] + ['推進 8波以上']
def p(L): return f"{round(100 * sum(e['okc'] for e in L) / len(L))}%（{len(L)}）" if len(L) >= 30 else (f'—（{len(L)}）' if L else '—')
F = [('H1 のダウ', lambda e: None if not e.get('h1') else e['h1'] == e['v']), ('H4 のダウ', lambda e: None if not e.get('h4') else e['h4'] == e['v']),
     ('日足のダウ', lambda e: None if not e.get('d1') else e['d1'] == e['v']), ('TL の時間足のダウ', lambda e: None if tld(e) is None else tld(e) == '同じ')]
out = ['# H4 の波ごとに、旗の同じ／逆を比べる（11 通貨、1/2）', '', 'スプ込み 2R の割合（件数）。30 件未満は —。', '']
for name, g in F:
    out += [f'## {name}（入りと同じ向き／逆向き）', '', '| H4 の波 | 全部 | 同じ | 逆 | 差（同じ − 逆） | 前半 同じ／逆 | 後半 同じ／逆 |', '|---|---|---|---|---|---|---|']
    for w in W:
        L = [e for e in ALL if h4n(e) == w]; S = [e for e in L if g(e) is True]; O = [e for e in L if g(e) is False]
        d = round(100 * (sum(e['okc'] for e in S) / len(S) - sum(e['okc'] for e in O) / len(O))) if len(S) >= 30 and len(O) >= 30 else None
        h = lambda X, a: [e for e in X if (yr(e['te']) <= 2014) == a]
        out.append(f"| {w} | {p(L)} | {p(S)} | {p(O)} | {'' if d is None else ('%+d' % d)} | {p(h(S, True))} ／ {p(h(O, True))} | {p(h(S, False))} ／ {p(h(O, False))} |")
    out.append('')
open('results/rep11w_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
