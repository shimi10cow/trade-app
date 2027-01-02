"""1/2 あなた「4 点以上をチャートで見る」: 裁量の点数 4 点以上（rep4score.py）から、ページに出せる 7 通貨で各 3 件（スプ込み 2R 届いた・届かずを混ぜ、年に散らす）→ results/sel_sc4_20270102.json。"""
import json, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4score.py')
B, parts, ka = G['B'], G['parts'], G['ka']
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
NM = ('推進 TL', '水平線', 'MA', '調整 TL 割れ')
out = {}
for s in PG:
    L = sorted([e for e in B if e['_s'] == s and sum(parts(e)) >= 4], key=lambda e: e['te'])
    ok = [e for e in L if e['okc']]; ng = [e for e in L if not e['okc']]
    pk = lambda X, m: X if len(X) <= m else [X[round(i * (len(X) - 1) / (m - 1))] for i in range(m)] if m > 1 else [X[len(X) // 2]]
    S = pk(ok, 1) + pk(ng, 2) if len(out) % 2 == 0 else pk(ok, 2) + pk(ng, 1)
    out[s] = {f"{e['te']},{e['v']}": dict(score=sum(parts(e)), parts=[[NM[i], p] for i, p in enumerate(parts(e)[:4]) if p], kinds='・'.join(sorted(ka(e))),
                                          res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）") for e in S}
    print(s, len(L), len(S))
json.dump(out, open('results/sel_sc4_20270102.json', 'w'), ensure_ascii=False, indent=1)
