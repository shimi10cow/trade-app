"""1/2 あなた「M15 で入った時の損切りの幅が明らかに大きい所は、リスクリワードが悪くなるので切っていいかな」（日足 3 波のチャートのコメント：損切り広い・広すぎる・M15 の形が悪いので損切りまでの幅が長い）:
今の条件（決めた切り＋CTMUST＋H4P10CUT、H4 押し 2・4・6・8 波）で、損切りの幅（入りの値段から損切りまで）÷ H4 の ATR（Ra4）ごとの成績。
一方向の切り「幅が x 以上は全部切る」の後も出す。あなたがコメントした入りの幅も出す。スプ込み 2R。読むだけ。"""
import runpy, io, contextlib, json, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4h8.py')
K3, h4n, c, COL, WS = G['K3'], G['h4n'], G['c'], G['COL'], G['WS']
Q = G['G']['G']; dn = Q['dn']
L = [e for e in K3 if h4n(e) in WS]
ra = lambda e: e.get('Ra4') or 0
BN = [(0, .5), (.5, .75), (.75, 1), (1, 1.25), (1.25, 1.5), (1.5, 2), (2, 99)]
out = ['# 損切りの幅 ÷ H4 の ATR（今の条件の後、11 通貨、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '',
       '## 1. 幅ごと', '', '| 幅（H4 の ATR の何倍） | H4 押し 2 波 | 4 波 | 6 波 | 8 波 | まとめ |', '|---|---|---|---|---|---|']
for a, b in BN:
    f = lambda e: a <= ra(e) < b
    out.append(f"| {a}〜{b if b < 99 else ''} | " + ' | '.join(c([e for e in L if h4n(e) == w and f(e)]) for w in WS) + f' | {c([e for e in L if f(e)])} |')
out += ['', '## 2. 「幅が x 以上は全部切る」', '', '| x | 切る入り | 切った後 | 切った後：日足 3 波 |', '|---|---|---|---|']
for x in (1, 1.25, 1.5, 2):
    out.append(f'| {x} | {c([e for e in L if ra(e) >= x])} | {c([e for e in L if ra(e) < x])} | {c([e for e in L if ra(e) < x and dn(e) == 3])} |')
out += ['', '## 3. 幅 × 日足の塊（まとめ）', '', '| 幅 | ' + ' | '.join(t for t, _ in COL) + ' |', '|---' * (len(COL) + 1) + '|']
for a, b in ((0, 1), (1, 1.5), (1.5, 99)):
    out.append(f"| {a}〜{b if b < 99 else ''} | " + ' | '.join(c([e for e in L if a <= ra(e) < b and f(e)]) for _, f in COL) + ' |')
# コメントした入り
import pandas as pd
ans = json.load(open('db/d3_ans_20270102.json')); sel = json.load(open('results/sel_dm_20270102.json'))
out += ['', '## 4. あなたがコメントした入りの幅', '', '| 入り | コメント | 幅 | 結果 |', '|---|---|---|---|']
KE = {(e['_s'], f"{e['te']},{e['v']}"): e for e in L}
for s, d in sel.items():
    for k, v in d.items():
        e = KE.get((s, k))
        if not e: continue
        tid = [i for i in ans if i.startswith(s) and ans[i].get('t') and abs(ans[i]['t'] - e['te']) < 1500]
        out.append(f"| {s} {pd.Timestamp(e['te'] * 60, unit='s'):%Y-%m-%d %H:%M} | {ans[tid[0]]['note'].strip() if tid else '（なし）'} | {ra(e):.2f} | {v['res']} |")
print('分布', [round(x, 2) for x in pd.Series([ra(e) for e in L]).quantile([.25, .5, .75, .9]).tolist()])
open('results/rep4slw_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
