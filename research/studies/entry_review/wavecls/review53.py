# 12/31 review53: あなた「砦は 4 時間の砦でしょ。水平線にカウントしてほしい」→ results/eu21c/review53.md。水平線＝H4 の出入口・ネック・2回止まった・前の高値・砦（5 つ全部）。
# (from review52) 12/31 review52: あなた「それぞれの DD まで出して。あと PF も。6 通貨と 11 通貨で」→ results/eu21c/review53.md（読むだけ）。
#  review51 の根拠（水平線＝H4 の出入口・ネック・2回止まった・前の高値。触れた後に届いた線も入れた）、カット 1・2 の後の枝。A2 の R（AUDUSD はなし）。
#  DD＝決済した順に R を足した線の、一番深い落ち込み。PF＝勝ちの R の合計 ÷ 負けの R の合計。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review51.py').read().split("def cell(g, a2on)")[0]
exec(src)
HZ = HZ + ('砦',)
hz = lambda e: bool(hks(e) & set(HZ)); tl = lambda e: tll(e) != 'なし'
GR = [('水平線 ＋ TL', lambda e: hz(e) and tl(e)), ('水平線だけ', lambda e: hz(e) and not tl(e)), ('TL だけ', lambda e: tl(e) and not hz(e)), ('水平線あり（TL だけを外した残り）', lambda e: hz(e)), ('全部', lambda e: True)]
def st(g):
    g = [e for e in g if e['r2'] is not None]
    if not g: return None
    ex = sorted(g, key=lambda e: e['te'] + X2h[(e['_s'], e['te'], e['v'])]); r = np.array([e['r2'] for e in ex]); eq = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    return len(g), r.sum(), r.mean(), dd, (w / l if l else float('inf')), r.sum() / dd if dd else float('inf')
o = ['# 根拠の組み合わせ別の DD と PF（水平線＝H4 の 5 つ、砦も入れる。枝、カット 1・2 の後、A2）', '', 'DD＝決済した順に R を足した線の一番深い落ち込み。PF＝勝ちの R の合計 ÷ 負けの R の合計。合計 ÷ DD が大きいほど、DD の割に稼げている。11 通貨は AUDUSD を除く 10 通貨（A2 を計算していない）。', '']
for lab, f in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨（AUDUSD を除く 10 通貨）', lambda e: True)):
    G = [e for e in L2 if f(e) and e['ma'].get('x') and e['pbn'] >= 2 and keep(e, '1')]
    o += [f'## {lab}', '', '| 根拠 | 件数 | 2R | 合計 R | 1 件 | DD | PF | 合計 ÷ DD |', '|---|---|---|---|---|---|---|---|']
    for nm, c in GR:
        g = [e for e in G if c(e)]; s = st(g)
        if s: o.append(f"| {nm} | {s[0]} | {p2([e for e in g if e['r2'] is not None]):.0f}% | {s[1]:+.0f}R | {s[2]:+.2f} | {s[3]:.0f}R | {s[4]:.2f} | {s[5]:.1f} |")
    o.append('')
open(f'{ER}/results/eu21c/review53.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
