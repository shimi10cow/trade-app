"""1/2 あなた「日足 3 波の条件はチャートで見たい。H1 の 1・2・3 波のエントリーをそれぞれ出して」: 今の条件（決めた切り＋CTMUST＋H4P10CUT、H4 押し 2・4・6・8 波）の
日足 3 波の入りから、ページに出せる 7 通貨 × H1 1・2・3 波 × 1 件（計 21 件）。H1 の波ごとに 届いた・届かず を成績に近い割合で混ぜ（各 3 勝 4 敗）、年に散らす。
→ results/sel_dm_20270102.json（mkdm と同じ形）。前の中身は results/sel_dm_20270102_before_d3.json に取っておく。"""
import json, runpy, io, contextlib, shutil, os
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4h8.py')
K3, h4n, WS = G['K3'], G['h4n'], G['WS']
Q = G['G']['G']; dn, n = Q['dn'], Q['n']
B = G['G']['A']; U = {}
for e in B['ALL']: U.setdefault((e['_s'], e['te'], e['v']), set()).update(e['kinds'])
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
WIN = {1: {'AUDUSD', 'EURJPY', 'CADJPY'}, 2: {'EURUSD', 'GBPJPY', 'AUDJPY'}, 3: {'GBPUSD', 'AUDUSD', 'GBPJPY'}}   # 各 H1 の波で 3 通貨が届いた、4 通貨が届かず
out = {s: {} for s in PG}
for h in (1, 2, 3):
    for i, s in enumerate(PG):
        L = sorted([e for e in K3 if e['_s'] == s and h4n(e) in WS and dn(e) == 3 and n(e) == h], key=lambda e: e['te'])
        X = [e for e in L if bool(e['okc']) == (s in WIN[h])] or L
        if not X: print('なし', s, h); continue
        e = X[(i * 3 + h) % len(X)] if len(X) > 1 else X[0]
        out[s][f"{e['te']},{e['v']}"] = dict(score=0, parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波"]], kinds='・'.join(sorted(U[(e['_s'], e['te'], e['v'])])),
                                             res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
        print(s, h, len(L), e['okc'])
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_d3.json'): shutil.copy(p, 'results/sel_dm_20270102_before_d3.json')
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
