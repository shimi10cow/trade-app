# 12/30 review10: あなた「9 通貨でよいよ。1 段目と 2 段目が最適なのか確かめよう」→ results/eu21c/review10.md（読むだけ）
#  元：全部の入り（同じ足・同じ向きは 1 つ＝dup==1）。9 通貨（ユーロドル eu21c・AUDUSD au21c は CTDIR=1 で回し直したもの）。
#  1 段目（nextpost の CUT1）を 2 つに分けた：1a＝H1 の 20・75 がクロス済みで、75 が逆向きか平ら。1b＝クロス済み・75 が向き・H1 が推進の 7 波以上。
#  2 段目：H1 の TL だけ × 20 と 75 の開き 2.66ATR 以上（1 段目の後に外す）。
#  見るもの：外す所の 2R・1 件あたり R（2R で +2、届かなければ −1 の目安）・各通貨の全体との差のたまたま度 z・通貨ごと・前半後半。外す所の 2R が 33% 未満なら外すと合計 R が増える。
import json, math
ER = '/home/user/trade-app/research/studies/entry_review'
PAIRS = [('ユーロドル', 'eu21c'), ('AUDUSD', 'au21c'), ('EURJPY', 'ej21'), ('USDJPY', 'uj21'), ('CADJPY', 'cj21'), ('USDCAD', 'uc21'), ('AUDJPY', 'aj21'), ('GBPUSD', 'gu21'), ('GBPJPY', 'gj21')]
GAP = 2.6628476609046245
def load(W):
    R = f'{ER}/results/{W}'; A = json.load(open(f'{R}/all.json')); HS = json.load(open(f'{R}/h1state.json'))
    E = [e for e in A if e['dup'] == 1]
    for e in E: e['hs'] = HS.get(f"{e['te']},{e['v']}") or {}
    return E
P = [(nm, load(W)) for nm, W in PAIRS]
h1 = lambda e: (e['lab'].get('H1') or {}).get('own') or {}
C1a = lambda e: bool(e['ma'].get('x') and not e['ma'].get('ok'))
C1b = lambda e: bool(e['ma'].get('x') and e['ma'].get('ok') and h1(e).get('ph') == '推進' and (h1(e).get('n') or 0) >= 7)
TLk = lambda s: s.startswith('推進TL')
isT = lambda hk: all(TLk(k) for k in hk.split('・')) and {k.split()[-1] for k in hk.split('・')} == {'H1'}
C2 = lambda e: isT(e['hk']) and (e['hs'].get('gap') or 0) >= GAP
r2 = lambda g: sum(x['mfe'] >= 2 for x in g) / len(g) if g else float('nan')
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
def cut_row(name, f, base_f=lambda e: True):
    out = []; exp = var = h = n = 0; dn = cnt = 0; cells = []
    for nm, E in P:
        B = [e for e in E if base_f(e)]; g = [e for e in B if f(e)]; p = r2(B)
        cells.append(f"{100*r2(g):.0f}%（{len(g)}）" if g else '—')
        if not g: continue
        k = sum(x['mfe'] >= 2 for x in g); n += len(g); h += k; exp += len(g) * p; var += len(g) * p * (1 - p); out += g
        if len(g) >= 10: cnt += 1; dn += r2(g) < p
    a = [e for e in out if e['yr'] <= 2014]; b = [e for e in out if e['yr'] > 2014]
    z = (h - exp) / math.sqrt(var) if var else 0
    return f"| {name} | {n} | {100*h/n:.0f}% | {tr(out)/n:+.2f} | {100*(h-exp)/n:+.0f} | {z:+.1f} | {dn}/{cnt} | {100*r2(a):.0f}%・{100*r2(b):.0f}% | {-tr(out):+d}R |", cells
o = ['# 1 段目・2 段目は本当に効いているか（9 通貨、全部の入り）', '',
     '元は全部の入り（同じ足・同じ向きは 1 つ）。ユーロドル・AUDUSD は CTDIR=1 で回し直したもの（eu21c・au21c）。', '',
     '目安の R：2R に届いたら +2、届かなければ −1。**外す所の 2R が 33% 未満なら、外すと合計 R が増える**。「差」＝外す所の 2R と、その通貨の元の 2R との差（9 通貨の平均）。たまたま度 z が −2 以下なら、たまたまではまず出ない悪さ。「元より下の通貨」＝外す所が 10 件以上ある通貨のうち、元より 2R が低かった数。', '',
     '全体（元）：' + '　'.join(f"{nm} {100*r2(E):.0f}%（{len(E)}）" for nm, E in P), '']
H = '| 外す条件 | 件数 | 外す所の 2R | 1 件あたり R | 差 | たまたま度 z | 元より下の通貨 | 前半・後半 | 外すと増える R |'; HL = '|---|---|---|---|---|---|---|---|---|'
rows = [('1 段目 全部（1a か 1b）', lambda e: C1a(e) or C1b(e), lambda e: True),
        ('1a：クロス済み・75 が逆向きか平ら', C1a, lambda e: True),
        ('1b：クロス済み・75 が向き・H1 推進 7 波以上', C1b, lambda e: True),
        ('2 段目：H1 の TL だけ × 20・75 の開き 2.66 以上（1 段目の後で）', C2, lambda e: not (C1a(e) or C1b(e))),
        ('2 段目を元から（1 段目なしで）', C2, lambda e: True)]
o += ['## 外す所の成績', '', H, HL]; per = []
for nm, f, bf in rows:
    line, cells = cut_row(nm, f, bf); o.append(line); per.append((nm, cells))
o += ['', '## 外す所の 2R を通貨ごとに', '', '| 外す条件 | ' + ' | '.join(n for n, _ in P) + ' |', '|---|' + '---|' * len(P)]
o += [f"| {nm} | " + ' | '.join(c) + ' |' for nm, c in per]
o += ['', '## 外した後に残る入り', '', '| 段 | ' + ' | '.join(n for n, _ in P) + ' | 9 通貨 |', '|---|' + '---|' * (len(P) + 1)]
for st, f in (('元（全部）', lambda e: True), ('1 段目の後', lambda e: not (C1a(e) or C1b(e))), ('2 段目の後', lambda e: not (C1a(e) or C1b(e)) and not C2(e)),
              ('1a だけ外す', lambda e: not C1a(e)), ('1b だけ外す', lambda e: not C1b(e))):
    G = [[e for e in E if f(e)] for _, E in P]; A = [e for g in G for e in g]
    o.append(f"| {st} | " + ' | '.join(f"{100*r2(g):.0f}%（{len(g)}）{tr(g)/len(g):+.2f}" for g in G) + f" | {100*r2(A):.0f}%（{len(A)}）{tr(A)/len(A):+.2f} 合計 {tr(A):+d}R |")
o += ['', '数字は 2R の率（件数）と 1 件あたり R。', '']
open(f'{ER}/results/eu21c/review10.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
