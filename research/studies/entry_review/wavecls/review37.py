# 12/31 review37: あなた「一回じゃあドル円とポンドドルも消して、DD とか見てみようか」→ results/eu21c/review37.md（読むだけ）。
#  物差し＝A2（+1.5R から H1、exit1.json）。1 回 1R。資産の線は決済した時刻の順に足す。同時に持つ数＝入ってから決済までが重なる数。
#  比べ：8 通貨・6 通貨（USDJPY・GBPUSD も消す）、参考に「H1 4 波を外す」（まだ決めていない）。
import sys, json, numpy as np, datetime; sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('AUDUSD', 'au21c'), ", "").replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21')]"))
n4 = lambda e: own(e, 'H4').get('n') or 0
X = {(s, te, v): (r, h) for s, te, v, r, h, _ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
B = [e for e in AL if e['_s'] != 'USDCAD' and n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2]
for e in B: e['r2'], e['hold'] = X[(e['_s'], e['te'], e['v'])]
def stats(g):
    ex = sorted(g, key=lambda e: e['te'] + e['hold']); eq = np.cumsum([e['r2'] for e in ex]); pk = np.maximum.accumulate(np.r_[0, eq])[1:]; dd = (pk - eq).max()
    i = int(np.argmax(pk - eq)); j = int(np.argmax(eq[:i + 1])) if i else 0
    ev = sorted([(e['te'], 1) for e in g] + [(e['te'] + e['hold'], -1) for e in g]); cur = mx = 0; t2 = 0; last = None
    for t, d in ev:
        if last is not None and cur >= 2: t2 += t - last
        cur += d; mx = max(mx, cur); last = t
    held = sum(e['hold'] for e in g)
    streak = best = 0
    for e in ex:
        streak = streak + 1 if e['r2'] < 0 else 0; best = max(best, streak)
    yr = {}
    for e in g: yr[e['yr']] = yr.get(e['yr'], 0) + e['r2']
    d = lambda t: (datetime.datetime(1970, 1, 1) + datetime.timedelta(minutes=int(t))).strftime('%Y-%m')
    return dict(n=len(g), tot=sum(e['r2'] for e in g), avg=np.mean([e['r2'] for e in g]), dd=dd, ddw=f"{d(ex[j]['te']+ex[j]['hold'])}〜{d(ex[i]['te']+ex[i]['hold'])}",
                rd=sum(e['r2'] for e in g) / dd, mx=mx, two=t2 / max(1, held), streak=best, worst=min(yr.values()), neg=sum(v < 0 for v in yr.values()), ny=len(yr),
                a=np.mean([e['r2'] for e in g if e['yr'] <= 2014]), b=np.mean([e['r2'] for e in g if e['yr'] > 2014]), yr=yr)
SIX = ('AUDJPY', 'GBPJPY', 'ユーロドル', 'CADJPY', 'EURJPY', 'USDCHF')
C = [('8 通貨', B), ('6 通貨（USDJPY・GBPUSD も消す）', [e for e in B if e['_s'] in SIX]),
     ('参考：8 通貨 − H1 4 波', [e for e in B if e['_f']['H1 の波'] != '4波']), ('参考：6 通貨 − H1 4 波', [e for e in B if e['_s'] in SIX and e['_f']['H1 の波'] != '4波'])]
S = [(nm, stats(g)) for nm, g in C]
o = ['# 6 通貨にした時の DD（物差し A2、1 回 1R、スプレッドなし）', '', '| | 件数 | 合計 R | 1 件あたり | 前半・後半 | 一番大きい DD | その時期 | 合計 ÷ DD | 負けの連続（最長） | 同時に持つ数（最大） | 持っている時間のうち 2 つ以上の割合 | 一番悪い年 | マイナスの年 |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for nm, s in S:
    o.append(f"| {nm} | {s['n']} | {s['tot']:+.0f} | {s['avg']:+.3f} | {s['a']:+.2f}・{s['b']:+.2f} | {s['dd']:.0f}R | {s['ddw']} | {s['rd']:.1f} | {s['streak']} | {s['mx']} | {100*s['two']:.0f}% | {s['worst']:+.0f}R | {s['neg']}/{s['ny']} |")
o += ['', '## 年ごとの合計 R', '', '| 年 | ' + ' | '.join(nm for nm, _ in S) + ' |', '|---|' + '---|' * len(S)]
for y in sorted(set().union(*[s['yr'] for _, s in S])): o.append(f'| {y} | ' + ' | '.join(f"{s['yr'].get(y, 0):+.0f}" for _, s in S) + ' |')
open(f'{ER}/results/eu21c/review37.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
