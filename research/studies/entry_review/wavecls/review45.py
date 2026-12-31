# 12/31 review45: あなた「911 件・41%・DD 42R、20 年で年 40 回くらい、月 2〜3 回。4 波・6 波だけと考えたら、まだもうちょい減らしてもいい。データから見て効果あるものありますか？」
#  → results/eu21c/review45.md（読むだけ）。カット 2（水平線を H1 の終値で越えた）の後の枝。主＝今の 6 通貨（A2 の R）、確かめ＝捨てた 5 通貨の枝（2R）。
#  1 つの条件だけ（_f の見方）。基準（仮）：外れる組 40 件以上・1 件あたり R が残りより 0.2 以上低い・前半後半とも低い・6 通貨中 4 以上でその通貨の残りより低い。
#  たまたま確かめ：通貨の中で R を混ぜて 50 回、同じ基準で何個出るか。捨てた 5 通貨で、外れる組の 2R が残りより低いかも出す。
import random
src = open('/home/user/trade-app/research/studies/entry_review/wavecls/review44.py').read().split("X2h = {")[0]
exec(src)
B = [e for e in E if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2 and e['_n'] == 0]
B6 = [e for e in B if e['_s'] in NOW6 and e['r2'] is not None]; B5 = [e for e in B if e['_s'] not in NOW6]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
GR = []
for k in B6[0]['_f']:
    for v in sorted({e['_f'][k] for e in B6}): GR.append((f'{k}：{v}', lambda e, k=k, v=v: e['_f'].get(k) == v))
def test(key):
    out = []
    for nm, f in GR:
        g = [e for e in B6 if f(e)]; r = [e for e in B6 if not f(e)]
        if len(g) < 40 or len(r) < 40: continue
        m, mr = np.mean([e[key] for e in g]), np.mean([e[key] for e in r])
        a = [e[key] for e in g if e['yr'] <= 2014]; b = [e[key] for e in g if e['yr'] > 2014]
        ra = [e[key] for e in r if e['yr'] <= 2014]; rb = [e[key] for e in r if e['yr'] > 2014]
        dn = cnt = 0
        for p in NOW6:
            x = [e[key] for e in g if e['_s'] == p]; y = [e[key] for e in r if e['_s'] == p]
            if len(x) >= 5 and y: cnt += 1; dn += np.mean(x) < np.mean(y)
        ok = m <= mr - 0.2 and a and b and np.mean(a) < np.mean(ra) and np.mean(b) < np.mean(rb) and cnt >= 4 and dn >= 4
        out.append((nm, f, len(g), m, mr, sum(e[key] for e in g), np.mean(a) if a else 0, np.mean(b) if b else 0, dn, cnt, ok))
    return out
res = test('r2'); hits = [x for x in res if x[-1]]
null = []
for t in range(50):
    random.seed(t)
    for p in NOW6:
        es = [e for e in B6 if e['_s'] == p]; rs = [e['r2'] for e in es]; random.shuffle(rs)
        for e, r in zip(es, rs): e['rn'] = r
    null.append(sum(x[-1] for x in test('rn')))
o = ['# カット 2 の後の枝で、まだ効く切り方があるか', '', f"6 通貨の枝（カット 2 の後）：{len(B6)} 件・A2 {np.mean([e['r2'] for e in B6]):+.3f}・2R {p2(B6):.0f}%。捨てた 5 通貨の枝：{len(B5)} 件・2R {p2(B5):.0f}%。", '',
     '基準（仮）：外れる組 40 件以上・1 件あたり R が残りより 0.2 以上低い・前半後半とも低い・6 通貨中 4 以上で低い。', '',
     f'基準に合った条件：**{len(hits)} 個**。たまたま（R を混ぜて 50 回）でも：中央 {int(np.median(null))} 個（{min(null)}〜{max(null)} 個）。', '',
     '| 条件 | 外れる件数 | 外れる組の A2 | 残りの A2 | 外れる組の合計 R | 前半・後半 | 低い通貨 | 捨てた 5 通貨：外れる組の 2R・残りの 2R（件数） |', '|---|---|---|---|---|---|---|---|']
for nm, f, n, m, mr, tot, a, b, dn, cnt, ok in sorted(res, key=lambda x: x[3] - x[4])[:25]:
    g5 = [e for e in B5 if f(e)]; r5 = [e for e in B5 if not f(e)]
    o.append(f"| {'**' if ok else ''}{nm}{'**' if ok else ''} | {n} | {m:+.2f} | {mr:+.2f} | {tot:+.0f} | {a:+.2f}・{b:+.2f} | {dn}/{cnt} | {p2(g5):.0f}%・{p2(r5):.0f}%（{len(g5)}） |")
open(f'{ER}/results/eu21c/review45.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
