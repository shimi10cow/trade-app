# 12/30 ldx2: あなた「1.5・1.75・2・2.25・2.5 と細かく刻んだ表を出す。境目を決めるのは EURJPY などを足して件数が増えてから」→ results/aud21/ldx2.md（読むだけ）
#  離れ（入った値段 − 根拠の線、ATR4）を細かく刻む・「x 以上」の積み上げも。2 段目の後 keep2a。決めるのは 2R、3R は参考（12/30 決めた）。
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/cmpsymR.py').read(); exec(src.split("W6 = ")[0])
lk = lambda e: '水平線あり' if lt(e) in ('水平線だけ', '水平線と TL') else 'TL だけ'
r23 = lambda g: f"{round(100*rr(g, 2))}・{round(100*rr(g, 3))}（{len(g)}）" if g else '—'
ED = [0, 1, 1.5, 1.75, 2, 2.25, 2.5, 99]
out = ['# 根拠の線からの離れを細かく刻む（2 段目の後 keep2a）', '', '数字は 2R・3R の届いた率 %（件数）。EU＝ユーロドル、AU＝AUDUSD。', '']
for k in ('水平線あり', 'TL だけ'):
    out += [f'### {k}：この範囲', '', '| 離れ ATR4 | EU | AU | 2 通貨合わせて |', '|---|---|---|---|']
    for a, b in zip(ED, ED[1:]):
        f = lambda e, a=a, b=b: lk(e) == k and a <= e['ldx'] < b; g1 = [e for e in EU if f(e)]; g2 = [e for e in AU if f(e)]
        out.append(f"| {a}〜{b if b < 99 else ''} | {r23(g1)} | {r23(g2)} | {r23(g1 + g2)} |")
    out += ['', f'### {k}：x 以上をまとめて（ここから上を切ったら、の目安）', '', '| 離れ ATR4 | EU | AU | 2 通貨合わせて |', '|---|---|---|---|']
    for a in (1.5, 1.75, 2, 2.25, 2.5):
        f = lambda e, a=a: lk(e) == k and e['ldx'] >= a; g1 = [e for e in EU if f(e)]; g2 = [e for e in AU if f(e)]
        out.append(f"| {a} 以上 | {r23(g1)} | {r23(g2)} | {r23(g1 + g2)} |")
    f = lambda e: lk(e) == k; g1 = [e for e in EU if f(e)]; g2 = [e for e in AU if f(e)]
    out += [f"| （{k} 全体） | {r23(g1)} | {r23(g2)} | {r23(g1 + g2)} |", '']
open(f'{ER}/results/aud21/ldx2.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
