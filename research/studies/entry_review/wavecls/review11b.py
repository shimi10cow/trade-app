# 12/31 review11b: あなた「向かってくる波も見てね。こっちが何波目かだけじゃなくて、調整が今 4時間なり 1時間なりでどれぐらいの波で向かってきてる所を狙ってるかも 1 つの指標。その観点でもう一度出し直して」
#  → results/eu21c/review11b.md（読むだけ）。9 通貨・全部の入り。逆向きの波（調整として向かってくる波）の数を H1・H4 で分け、2R・たまたま度 z・元より低い通貨・前半後半を出す。
#  逆向きの波の数え：入る向きと反対向きのダウで、今何波目か（推進＝調整がまだ伸びている所、押し＝調整の中の戻り）。
import json
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review11.py').read().split("hit = scan()")[0])
def oc(e, tf):
    d = (e['lab'].get(tf) or {}).get('opp') or {}; n = d.get('n')
    if not n: return '逆の数えなし'
    return f"逆 {n if n < 5 else '5以上'}波"
def ocp(e, tf):
    d = (e['lab'].get(tf) or {}).get('opp') or {}; n = d.get('n')
    if not n: return '逆の数えなし'
    return f"逆 {n if n < 5 else '5以上'}波（{d.get('ph')}）"
L = lambda nm, s: f"| {nm} | {s['n']} | {100*s['p']:.0f}% | {s['z']:+.1f} | {s['dn']}/{s['cnt']} | {100*s['ra']:.0f}%・{100*s['rb']:.0f}% | {s['dr']:+d}R |"
H = '| 分け方 | 件数 | 2R | たまたま度 z | 元より低い通貨 | 前半・後半 | 外すと増える R |'; HL = '|---|---|---|---|---|---|---|'
def grade0(g):
    s = grade(g) if len(g) >= 50 else None
    if s: return s
    import math, collections
    return None
o = ['# 向かってくる調整の波（逆向きの波）で分ける（9 通貨、全部の入り）', '',
     f"元：{len(AL)} 件・2R {100*sum(x['mfe']>=2 for x in AL)/len(AL):.0f}%。z が −3 以下・前半後半とも悪い・7 割以上の通貨で低い、なら「どこでもダメ」に近い。", '']
for tf in ('H1', 'H4'):
    for nm, f in ((f'{tf} の逆向きの波', lambda e, tf=tf: oc(e, tf)), (f'{tf} の逆向きの波（段階つき）', lambda e, tf=tf: ocp(e, tf))):
        o += [f'## {nm}', '', H, HL]
        vs = {}
        for e in AL: vs.setdefault(f(e), []).append(e)
        for v in sorted(vs):
            s = grade(vs[v])
            if s: o.append(L(v, s))
        o.append('')
o += ['## H4 の逆向きの波 × H1 の逆向きの波', '', H, HL]
vs = {}
for e in AL: vs.setdefault((oc(e, 'H4'), oc(e, 'H1')), []).append(e)
for k in sorted(vs):
    s = grade(vs[k])
    if s: o.append(L(f'H4 {k[0]} × H1 {k[1]}', s))
o += ['', '## 自分の向きの波 × 逆向きの波（H1）', '', H, HL]
vs = {}
for e in AL: vs.setdefault((wv(e, 'H1'), oc(e, 'H1')), []).append(e)
for k in sorted(vs):
    s = grade(vs[k])
    if s: o.append(L(f'H1 自分 {k[0]} × {k[1]}', s))
o += ['', '## 自分の向きの波 × 逆向きの波（H4）', '', H, HL]
vs = {}
for e in AL: vs.setdefault((wv(e, 'H4'), oc(e, 'H4')), []).append(e)
for k in sorted(vs):
    s = grade(vs[k])
    if s: o.append(L(f'H4 自分 {k[0]} × {k[1]}', s))
open(f'{ER}/results/eu21c/review11b.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
