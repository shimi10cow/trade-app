"""1/2 あなた「① は完璧。③（ネックの前に M15 の高値がない）と ②（上げてきて 1 回押して線に触れて、その高値を抜いた）をチャートで。
高値切り上げで注意すべきは、値幅がかなり離れた所を見ている時（リスクが高い）。その傾向も見て、チャートにも織り交ぜて。2 種類 15 件ずつ、② は続けて、③ も続けて（交互にしない）」:
1) ダウ転換 ①②③ × ネックの高さ（nk.pr＝ネック − 底、ATR4）の成績 → results/rep4dowpr_20270102.md。
2) 選び：ページに出せる 7 通貨を ③ の組と ② の組に分けて（通貨ごとに続けて見られるように）、各 15 件、ネックの高さを散らし、届いた・届かずを混ぜる（各 6 件届いた）。
   ② は 1 つ前の M15 の高値（ネック以下）を線で描く。→ results/sel_dm_20270102.json（前は _before_dow23.json）。"""
import runpy, io, contextlib, json, os, shutil, collections
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4dow.py')
D, c, cat, NM, PREV, h4n, WS = G['D'], G['c'], G['cat'], G['NM'], G['PREV'], G['h4n'], G['WS']
Q = G['G']; dn, n = Q['dn'], Q['n']; ks = G['ks']
pr = lambda e: e['nk'].get('pr') or 0
BN = [(0, .5), (.5, 1), (1, 1.5), (1.5, 2), (2, 99)]
out = ['# ダウ転換 ①②③ × ネックの高さ（ネック − 底、H4 の ATR の何倍、今の条件の後、1/2）', '', 'セル＝スプ込み 2R（件数）前半/後半。', '',
       '| ネックの高さ | ' + ' | '.join(NM[k] for k in NM) + ' | 全部 |', '|---' * 5 + '|']
for a, b in BN:
    f = lambda e: a <= pr(e) < b
    out.append(f"| {a}〜{b if b < 99 else ''} | " + ' | '.join(c([e for e in D if cat(e) == k and f(e)]) for k in NM) + f' | {c([e for e in D if f(e)])} |')
open('results/rep4dowpr_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
PG = ['EURUSD', 'AUDUSD', 'GBPUSD', 'EURJPY', 'GBPJPY', 'AUDJPY', 'CADJPY']
n3 = collections.Counter(e['_s'] for e in D if cat(e) == '③' and e['_s'] in PG); print('③ の件数', n3)
G3, acc = [], 0
for s, k in n3.most_common():
    if acc >= 15: break
    G3.append(s); acc += min(k, 5)
G2 = [s for s in PG if s not in G3]; print('③ の組', G3, '② の組', G2)
def spread(X, m, wins):
    X = sorted(X, key=pr); W = [e for e in X if e['okc']]; Lz = [e for e in X if not e['okc']]
    pk = lambda Y, k: [Y[round(i * (len(Y) - 1) / max(1, k - 1))] for i in range(k)] if len(Y) >= k else Y
    return pk(W, min(wins, len(W))) + pk(Lz, m - min(wins, len(W)))
out2 = {s: {} for s in PG}
for grp, syms in (('③', G3), ('②', G2)):
    per = [15 // len(syms) + (1 if i < 15 % len(syms) else 0) for i in range(len(syms))]
    for s, m in zip(syms, per):
        X = [e for e in D if cat(e) == grp and e['_s'] == s]
        S = spread(X, m, round(m * 0.4))
        for e in S:
            xl = []
            if grp == '②' and id(e) in PREV:
                tp, pp = PREV[id(e)]; xl = [dict(k='hz', lab='1 つ前の M15 の高値（ネック以下）' if e['v'] > 0 else '1 つ前の M15 の安値（ネック以上）', tf='M15', ta=tp, pa=pp, tb=e['te'], pb=pp, t0=tp, br=0)]
            nm = NM[grp]
            look = f"ダウ転換の {nm}。ネックの高さ（ネック − 底）は H4 の ATR の {pr(e):.2f} 倍。" + ("線は 1 つ前の M15 の高値（ネックより低い）。" if grp == '②' else "ネックの前（触れる 24 時間前から）に M15 の高値がない。") + " あなたなら入る・入らないと、その理由。"
            out2[s][f"{e['te']},{e['v']}"] = dict(score=0, item=grp, xl=xl, look=look, parts=[['H4', h4n(e).replace('以上', '')], ['日足', f"{dn(e)} 波"], ['H1', f"{n(e)} 波" if n(e) else '数えなし']],
                                                   kinds='・'.join(sorted(ks(e))), res='スプ込み 2R 届いた' if e['okc'] else f"スプ込み 2R 届かず（最大 {e['mfe']:.1f}R、スプ抜き）")
            print(grp, s, pd.Timestamp(e['te'] * 60, unit='s'), round(pr(e), 2), e['okc'])
p = 'results/sel_dm_20270102.json'
if not os.path.exists('results/sel_dm_20270102_before_dow23.json'): shutil.copy(p, 'results/sel_dm_20270102_before_dow23.json')
json.dump(out2, open(p, 'w'), ensure_ascii=False, indent=1)
