"""1/2 あなた「今の土台を出して。重なり（同じ足・同じ向き）を消したとき」: H4 押し 4 波の EA の土台（消し 3 つ＋重なり 1 件）を、消しの段階・通貨・H1 の波・年ごとに。
スプ込み 2R。損切り 1R・利確 2R として 1 回あたりの R＝3p−1（スプは 2R の判定に入れた）。読むだけ。"""
import runpy, io, contextlib, collections
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path('wavecls/rep4ma.py')
K0, r, yr, st, basis, n = G['K'], G['r'], G['yr'], G['st'], G['basis'], G['n']
S = G['G']['G']['G']['S']; L4 = G['G']['G']['G']['L4']
ev = lambda L: 3 * r(L) / 100 - 1
c = lambda L: f"{len(L)} 件・{r(L):.1f}%・{ev(L):+.2f}R" if L else '—'
s1 = [e for e in L4 if not (n(e) and n(e) >= 7)]
s2 = [e for e in s1 if not (basis(e) == 'TL H1 だけ' and n(e) and n(e) >= 5)]
s3 = [e for e in s2 if not ((st(e) or {}).get('gap') is not None and st(e)['gap'] >= 3)]
B = [e for e in s3 if e['dup'] == 1]
h = lambda L: f"{r([e for e in L if yr(e['te']) <= 2014]):.0f} / {r([e for e in L if yr(e['te']) > 2014]):.0f}%"
out = ['# H4 押し 4 波の EA：今の土台（11 通貨、重なりは 1 件、1/2）', '', '2R＝スプ込み。1 回あたりの R＝2R の割合 × 3 − 1（損切り 1R・利確 2R の時。0 がとんとん）。', '',
       '## 消しの段階', '', '| 段階 | 件数・2R・1 回あたり | 前半 / 後半 |', '|---|---|---|']
for t, L in (('H4 押し 4 波（全部）', L4), ('① H1 の 7 波以上を消す', s1), ('② H1 の TL だけの H1 5 波以降を消す', s2), ('③ H1 の 20−75 の開き 3 以上を消す', s3), ('④ 同じ足・同じ向きの重なりを 1 件に', B)):
    out.append(f'| {t} | {c(L)} | {h(L)} |')
out += ['', '## 通貨ごと（土台）', '', '| 通貨 | 件数・2R・1 回あたり | 前半 / 後半 |', '|---|---|---|']
for s in S:
    L = [e for e in B if e['_s'] == s]; out.append(f'| {s} | {c(L)} | {h(L) if any(yr(e["te"]) <= 2014 for e in L) else "— / " + f"{r(L):.0f}%"} |')
out += ['', '## H1 の波ごと（土台）', '', '| H1 の波 | 件数・2R・1 回あたり | 前半 / 後半 |', '|---|---|---|']
for k in range(1, 7):
    L = [e for e in B if n(e) == k]
    if L: out.append(f"| {k} 波（{'推進' if k % 2 else '押し'}） | {c(L)} | {h(L)} |")
out += ['', '## 年ごと（土台、11 通貨まとめ）', '', '| 年 | 件数 | 2R | 1 回あたり |', '|---|---|---|---|']
Y = collections.defaultdict(list)
for e in B: Y[yr(e['te'])].append(e)
for y in sorted(Y): out.append(f'| {y} | {len(Y[y])} | {r(Y[y]):.0f}% | {ev(Y[y]):+.2f}R |')
pos = sum(1 for y in Y if ev(Y[y]) > 0); out.append(f'\n1 回あたりがプラスの年：{pos} / {len(Y)} 年')
open('results/rep4base_20270102.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
