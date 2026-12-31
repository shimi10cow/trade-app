# 12/31 review54: あなた「TL だけの入りを分けていったらいい。H4 は 4・6 波に固定されてるから、伸び率とか。あと日足の波の位置とか。データで探してみて」
#  → results/eu21c/review54.md（読むだけ）。今の 6 通貨の枝・TL だけ（水平線＝H4 の 5 つがない）638 件、A2。記録にある見方（review17 の FEAT）を 1 つずつ。
#  各値の組を外した時、TL だけの合計 R・DD・PF がどう変わるか。基準（仮）：外れる組 30 件以上・1 件 R が残りより 0.2 以上低い・前半後半とも低い・6 通貨中 4 以上で低い。
#  たまたま確かめ：通貨の中で R を混ぜて 50 回。確かめ：捨てた 4 通貨（AUDUSD を除く）の TL だけで、外れる組の 1 件 R が残りより低いか。
import random
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review53.py').read().split("o = ['# 根拠の組み合わせ別の DD")[0]
exec(src)
B = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2 and keep(e, '1') and tl(e) and not hz(e) and e['r2'] is not None]
T6 = [e for e in B if e['_s'] in NOW6]; T4 = [e for e in B if e['_s'] not in NOW6]
GR = []
for k in T6[0]['_f']:
    for v in sorted({str(e['_f'].get(k)) for e in T6}): GR.append((f'{k}：{v}', lambda e, k=k, v=v: str(e['_f'].get(k)) == v))
def test(L, key):
    out = []
    for nm, f in GR:
        g = [e for e in L if f(e)]; r = [e for e in L if not f(e)]
        if len(g) < 30 or len(r) < 30: continue
        m, mr = np.mean([e[key] for e in g]), np.mean([e[key] for e in r])
        a = [e[key] for e in g if e['yr'] <= 2014]; b = [e[key] for e in g if e['yr'] > 2014]; ra = [e[key] for e in r if e['yr'] <= 2014]; rb = [e[key] for e in r if e['yr'] > 2014]
        dn = cnt = 0
        for p in NOW6:
            x = [e[key] for e in g if e['_s'] == p]; y = [e[key] for e in r if e['_s'] == p]
            if len(x) >= 5 and y: cnt += 1; dn += np.mean(x) < np.mean(y)
        ok = m <= mr - 0.2 and a and b and ra and rb and np.mean(a) < np.mean(ra) and np.mean(b) < np.mean(rb) and cnt >= 4 and dn >= 4
        out.append((nm, f, len(g), m, mr, np.mean(a) if a else 0, np.mean(b) if b else 0, dn, cnt, ok))
    return out
res = test(T6, 'r2'); hits = [x for x in res if x[-1]]
null = []
for t in range(50):
    random.seed(t)
    for p in NOW6:
        es = [e for e in T6 if e['_s'] == p]; rs = [e['r2'] for e in es]; random.shuffle(rs)
        for e, r in zip(es, rs): e['rn'] = r
    null.append(sum(x[-1] for x in test(T6, 'rn')))
s0 = st(T6)
o = ['# TL だけの入りを分ける（今の 6 通貨の枝、カット 1・2 の後、A2）', '',
     f"TL だけ {s0[0]} 件・合計 {s0[1]:+.0f}R・1 件 {s0[2]:+.2f}・DD {s0[3]:.0f}R・PF {s0[4]:.2f}。捨てた 4 通貨の TL だけ {len(T4)} 件・1 件 {np.mean([e['r2'] for e in T4]):+.2f}。", '',
     '基準（仮）：外れる組 30 件以上・1 件 R が残りより 0.2 以上低い・前半後半とも低い・6 通貨中 4 以上で低い。', '',
     f"基準に合った条件：**{len(hits)} 個**。たまたま（R を混ぜて 50 回）：中央 {int(np.median(null))} 個（{min(null)}〜{max(null)} 個）。", '',
     '| 条件 | 外れる件数 | 外れる組 1 件 | 残り 1 件 | 前半・後半 | 低い通貨 | 外した後の TL だけ（合計・DD・PF） | 捨てた 4 通貨：外れる組・残り 1 件（件数） |', '|---|---|---|---|---|---|---|---|']
for nm, f, n, m, mr, a, b, dn, cnt, ok in sorted(res, key=lambda x: x[3] - x[4])[:30]:
    s = st([e for e in T6 if not f(e)]); g4 = [e['r2'] for e in T4 if f(e)]; r4 = [e['r2'] for e in T4 if not f(e)]
    o.append(f"| {'**' if ok else ''}{nm}{'**' if ok else ''} | {n} | {m:+.2f} | {mr:+.2f} | {a:+.2f}・{b:+.2f} | {dn}/{cnt} | {s[1]:+.0f}R・{s[3]:.0f}R・{s[4]:.2f} | {np.mean(g4) if g4 else 0:+.2f}・{np.mean(r4) if r4 else 0:+.2f}（{len(g4)}） |")
open(f'{ER}/results/eu21c/review54.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
