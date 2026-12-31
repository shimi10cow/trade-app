# 12/31 review25: あなた「2・3 以上でまとめて。次、押しが何回続くと効かなくなるのか測りたい。もしくは H1 の波何波以上とか」
#  → results/eu21c/review25.md（読むだけ）。土台：外す 1 番の後、H4 4波・6波、H1 の押し 2 回目以上（9 通貨）。押しの回数ごと・H1 の波ごと（自分の向き）、「この回数以上」の累計、前半後半、H4 4波・6波。
import sys; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0])
n4 = lambda e: own(e, 'H4').get('n') or 0; n1 = lambda e: own(e, 'H1').get('n') or 0
B = [e for e in AL if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
tr = lambda g: sum(2 if x['mfe'] >= 2 else -1 for x in g)
R2 = lambda g: (f"{100*sum(x['mfe']>=2 for x in g)/len(g):.0f}%（{len(g)}）" + ('・' if len(g) < 30 else '')) if g else '—'
def tab(title, f, vals, lab):
    r = [f'## {title}', '', f'| {lab} | 件数 | 2R | 1 件あたり R | 前半 | 後半 | H4 4波 | H4 6波 | | {lab}（これ以上） | 2R（件数） |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for v, nm in vals:
        g = [e for e in B if f(e) == v] if not callable(v) else [e for e in B if v(f(e))]
        ge = [e for e in B if f(e) >= (v if not callable(v) else 99)] if not callable(v) else []
        if not g: continue
        r.append(f"| {nm} | {len(g)} | {100*sum(x['mfe']>=2 for x in g)/len(g):.0f}% | {tr(g)/len(g):+.2f} | {R2([e for e in g if e['yr']<=2014])} | {R2([e for e in g if e['yr']>2014])} | {R2([e for e in g if n4(e)==4])} | {R2([e for e in g if n4(e)==6])} | | {nm if callable(v) else nm + ' 以上'} | {R2(g if callable(v) else [e for e in B if f(e) >= v])} |")
    return r + ['']
o = ['# 押しが何回続くと効かなくなるか・H1 の波何波以上か（9 通貨、外す 1 番の後・H4 4波・6波・H1 押し 2 回目以上）', '',
     f"土台：{len(B)} 件・2R {100*sum(x['mfe']>=2 for x in B)/len(B):.0f}%・合計 {tr(B):+d}R。押しの回数＝H1 の 20・75 クロス後に何回目の押しか（案 D の数え直しをした回数）。各マスは 2R（件数）、30 件未満に「・」。", '']
mx = max(e['pbn'] for e in B)
o += tab('押しの回数', lambda e: e['pbn'], [(k, f'{k} 回目') for k in range(2, 9)] + [(lambda x: x >= 9, '9 回目以上')], '押し')
o += tab('H1 の波（自分の向き）', n1, [(0, '数えなし')] + [(k, f'{k}波') for k in range(1, 11)] + [(lambda x: x >= 11, '11波以上')], 'H1 の波')
o += ['## 押しの回数 × H1 の波', '', '| 押し ＼ H1 の波 | 1〜2波 | 3〜4波 | 5〜6波 | 7〜8波 | 9波以上 | 数えなし |', '|---|---|---|---|---|---|---|']
wb = lambda n: '数えなし' if not n else '1〜2波' if n <= 2 else '3〜4波' if n <= 4 else '5〜6波' if n <= 6 else '7〜8波' if n <= 8 else '9波以上'
for nm, f in (('2 回目', lambda e: e['pbn'] == 2), ('3 回目', lambda e: e['pbn'] == 3), ('4 回目', lambda e: e['pbn'] == 4), ('5〜6 回目', lambda e: 5 <= e['pbn'] <= 6), ('7 回目以上', lambda e: e['pbn'] >= 7)):
    o.append(f'| {nm} | ' + ' | '.join(R2([e for e in B if f(e) and wb(n1(e)) == w]) for w in ('1〜2波', '3〜4波', '5〜6波', '7〜8波', '9波以上', '数えなし')) + ' |')
o += ['', f'押しの回数の一番大きい値：{mx}。']
open(f'{ER}/results/eu21c/review25.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
