"""1/2 あなた「OK、チャート見る」: A＝H4 押し 4・6 波＋土台の切り＋D（日足 1〜2 波）＋M（H1 の MA ok）から、ページに出せる 7 通貨で各 3 件
（スプ込み 2R 届いた・届かずを混ぜ、年に散らす）→ results/sel_dm_20270102.json（mksc4 と同じ形：score・parts・kinds・res）。"""
import json, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4allw.py')
K, h4n, D, M, dn, n = G['K'], G['h4n'], G['D'], G['M'], G['dn'], G['n']
ka = lambda e: set(e['kinds'])
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
out = {}
for s in PG:
    L = sorted([e for e in K if e['_s'] == s and h4n(e) in ('押し 4波', '押し 6波') and D(e) and M(e)], key=lambda e: e['te'])
    ok = [e for e in L if e['okc']]; ng = [e for e in L if not e['okc']]
    pk = lambda X, m: X if len(X) <= m else [X[round(i * (len(X) - 1) / (m - 1))] for i in range(m)] if m > 1 else [X[len(X) // 2]]
    S = pk(ok, 1) + pk(ng, 2) if len(out) % 2 == 0 else pk(ok, 2) + pk(ng, 1)
    out[s] = {f"{e['te']},{e['v']}": dict(score=0, parts=[['H4', h4n(e)], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']], kinds='・'.join(sorted(ka(e))),
                                          res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）") for e in S}
    print(s, len(L), len(S))
json.dump(out, open('results/sel_dm_20270102.json', 'w'), ensure_ascii=False, indent=1)
