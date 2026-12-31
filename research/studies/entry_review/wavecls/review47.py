# 12/31 review47: あなた「同時に持つ数を決めるのはありかなと思っている。まず DD の中身を見たい」→ results/eu21c/review47.md（読むだけ）。
#  今の 6 通貨の枝（カット 1・2 の後、911 件）、A2 の R と持っていた時間。決済した時刻の順に R を足した線で DD を見る。
# (from review44) 12/31 review44: あなた「波が進んだ時（1 時間でも 4 時間でも）、その先で 1 時間足の TL だけで入ってるやつは成績が悪いと思う、それを切りたい。あと水平線（H1 の終値で割れたやつ）も切りたい。最初に区切ったマスでどれだけ変わるか見たい」
#  → results/eu21c/review44.md。カット A：根拠が H1 の TL だけ × 波が進んだ（A1 H1 が 5 波以上・A2 H4 が 6 波・A3 どちらか）。カット B：根拠の水平線を、触れた後〜入るまでに H1 の終値で越えた。
#  土台（H4 4・6 波）と枝（土台 × H1 押し 2 回目以上）、6 通貨（主）と 11 通貨。物差し：2R・A2（枝だけ、10 通貨分）の合計・1 件あたり・DD。
# (from review41b) 12/31 review41b: あなた「OK、1（11 通貨で同じ向きか）に進んでいい。TL の割れと水平線の割れは違う可能性があるから、データを見てから考えよう」→ results/eu21c/review41b.md。FX 11 通貨（捨てた 5 通貨も）。通貨ごとに、H1 の終値で越えていない・越えた の 2 つ。
# (from review41) 12/31 review41: あなた「H1 の実体もそうやし、抜けの大きさもそうやし、時間もちょっと考えたい。実体で抜けてる時間、2 時間分なのかとか」→ results/eu21c/review41.md（読むだけ）。review40（WIN=touch）を H1 で：触れた所〜入るまでの H1 の足（終値の時刻が触れた後〜入るまで）。
#  ① H1 の終値で越えた本数（＝時間）② H1 の終値で越えた深さ（ATR4）③ 続けて越えた一番長い本数。水平線が複数あれば ① が一番多い線。
# (from review40) 12/31 review40: あなた「その方針で、水平線をどれくらい割ったらダメかを 3 つ見てほしい。全体で見るのと、ある程度エッジがある所でも機能しているか、の 2 点。通貨は全部でなくていい、傾向が見える数で」
#  → results/eu21c/review40.md（読むだけ）。今の 6 通貨。根拠に水平線がある入りだけ（水平線が複数あれば一番割られている線）。
#  3 つ：① ヒゲで越えた深さ（ATR4）② 実体（M15 の終値）で越えた深さ（ATR4）③ 越えていた時間（M15 の終値が線の向こうにあった本数 × 15 分）。
#  WIN=touch：触れた 1 時間前〜入るまで（12/31 見つけた：24 時間ではネック・出入口・前の高値が抜ける前の時間を拾ってしまう）。
#  見る時間：触れる前 24 時間〜入るまで（線を割ってから戻ってきて触れた形を拾うため）。
#  全体＝段 0（全部の入り、カット 1 の後）、エッジがある所＝段 2（土台 H4 4・6 波）。参考に段 3（枝、A2 も）。物差し：2R に届いた割合・tr（+2 / −1）。
import sys, os, json, numpy as np, pandas as pd; WIN = os.environ.get('WIN', '24h'); sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21'), ('CHFJPY', 'cf21')]"))
sys.path.insert(0, SP); from rvlib import server_to_jst_min
n4 = lambda e: own(e, 'H4').get('n') or 0
SIX = {'AUDJPY': 'AUDJPY', 'GBPJPY': 'GBPJPY', 'ユーロドル': 'EURUSD', 'CADJPY': 'CADJPY', 'EURJPY': 'EURJPY', 'USDCHF': 'USDCHF', 'USDJPY': 'USDJPY', 'GBPUSD': 'GBPUSD', 'USDCAD': 'USDCAD', 'CHFJPY': 'CHFJPY', 'AUDUSD': 'AUDUSD'}
NOW6 = ('AUDJPY', 'GBPJPY', 'ユーロドル', 'CADJPY', 'EURJPY', 'USDCHF')
X2 = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
E = []
for nm, sym in SIX.items():
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); Xb = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(Xb.index)) + 60); H, L, C = Xb.h.values, Xb.l.values, Xb.c.values
    for e in AL:
        if e['_s'] != nm: continue
        hz = [g['p'] for g in e.get('gx') or [] if 'p1' not in g and 'p' in g]
        e['r2'] = X2.get((nm, e['te'], e['v'])); e['_n'] = 0; E.append(e)
        if not hz: continue
        v, a4 = e['v'], e['a4']; a = MJ.searchsorted(e['t0'], 'right'); b = MJ.searchsorted(e['te'], 'right')
        if b <= a: continue
        ext = L[a:b] if v > 0 else H[a:b]; best = None
        for p in hz:
            x = (-v * (C[a:b] - p)) > 0; bd = float((-v * (C[a:b] - p)).max() / a4); nb = int(x.sum()); run = cur = 0
            for y in x: cur = cur + 1 if y else 0; run = max(run, cur)
            if best is None or (nb, bd) > best[:2]: best = (nb, bd, run)
        e['_n'], e['_b'], e['_r'] = best
X2h = {(s, te, v): h for s, te, v, r, h, _ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}

import collections
JPY = {'AUDJPY', 'GBPJPY', 'CADJPY', 'EURJPY'}
B = [e for e in E if e['_s'] in NOW6 and n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2 and e['_n'] == 0 and e['r2'] is not None]
for e in B: e['_x'] = e['te'] + X2h[(e['_s'], e['te'], e['v'])]
dt = lambda t: pd.Timestamp(int(t) * 60, unit='s').strftime('%Y-%m-%d')
ex = sorted(B, key=lambda e: e['_x']); eq = np.cumsum([e['r2'] for e in ex]); pk = np.maximum.accumulate(np.r_[0, eq])[1:]; dd = pk - eq
o = ['# DD の中身（今の 6 通貨の枝、カット 1・2 の後）', '', f"{len(B)} 件・A2 合計 {eq[-1]:+.0f}R・一番深い DD {dd.max():.0f}R。決済した順に R を足して見る。円＝AUDJPY・GBPJPY・CADJPY・EURJPY。", '']
# DD periods: from a peak to recovery
per = []; i = 0
while i < len(ex):
    if dd[i] > 0:
        j = i
        while j < len(ex) and dd[j] > 0: j += 1
        k = i + int(np.argmax(dd[i:j])); per.append((dd[k], i, k, j)); i = j
    else: i += 1
per.sort(reverse=True)
o += ['## 深い DD 上位 5 つ', '', '| 深さ | 始まり（山） | 底 | 戻った | 山から底までの件数 | 勝ち・負け | 通貨ごとの R（山から底まで） | 円の件数 |', '|---|---|---|---|---|---|---|---|']
for d, i, k, j in per[:5]:
    seg = ex[i:k + 1]; byp = collections.defaultdict(float)
    for e in seg: byp[e['_s']] += e['r2']
    o.append(f"| {d:.0f}R | {dt(ex[i-1]['_x']) if i else dt(ex[0]['te'])} | {dt(ex[k]['_x'])} | {dt(ex[j]['_x']) if j < len(ex) else 'まだ'} | {len(seg)} | {sum(e['r2'] > 0 for e in seg)}・{sum(e['r2'] <= 0 for e in seg)} | {'、'.join(f'{p} {r:+.0f}' for p, r in sorted(byp.items(), key=lambda x: x[1]))} | {sum(e['_s'] in JPY for e in seg)}/{len(seg)} |")
o.append('')
# concurrency at entry
def openat(e):
    return [x for x in B if x is not e and x['te'] <= e['te'] < x['_x']]
for e in B: op = openat(e); e['_o'] = len(op); e['_oj'] = sum(x['_s'] in JPY for x in op); e['_os'] = sum(x['_s'] in JPY and x['v'] == e['v'] for x in op)
o += ['## 入る時に、もう持っていた数', '', '| 持っていた数（全部） | 件数 | 1 件あたり R | 合計 R | 負け（−1R 近く）の割合 |', '|---|---|---|---|---|']
for lab, f in (('0', lambda e: e['_o'] == 0), ('1', lambda e: e['_o'] == 1), ('2', lambda e: e['_o'] == 2), ('3 以上', lambda e: e['_o'] >= 3)):
    g = [e for e in B if f(e)]; o.append(f"| {lab} | {len(g)} | {np.mean([e['r2'] for e in g]):+.2f} | {sum(e['r2'] for e in g):+.0f} | {100*np.mean([e['r2'] <= -0.8 for e in g]):.0f}% |")
o += ['', '| 円の入りで、もう持っていた円（同じ向き） | 件数 | 1 件あたり R | 合計 R | 負けの割合 |', '|---|---|---|---|---|']
J = [e for e in B if e['_s'] in JPY]
for lab, f in (('0', lambda e: e['_os'] == 0), ('1', lambda e: e['_os'] == 1), ('2', lambda e: e['_os'] == 2), ('3 以上', lambda e: e['_os'] >= 3)):
    g = [e for e in J if f(e)]
    if g: o.append(f"| {lab} | {len(g)} | {np.mean([e['r2'] for e in g]):+.2f} | {sum(e['r2'] for e in g):+.0f} | {100*np.mean([e['r2'] <= -0.8 for e in g]):.0f}% |")
o += ['', '## 同じ日（24 時間以内）に入った円の入りが、そろって負けた回数', '']
cl = 0; used = set()
for e in sorted(J, key=lambda e: e['te']):
    if id(e) in used: continue
    g = [x for x in J if e['te'] <= x['te'] < e['te'] + 1440 and x['v'] == e['v']]
    if len(g) >= 2:
        for x in g: used.add(id(x))
        if all(x['r2'] <= 0 for x in g): cl += 1
o.append(f"円で 24 時間以内に同じ向きで 2 件以上入った組のうち、全部負けた組：{cl} 回")
o += ['', '## 年ごと', '', '| 年 | 件数 | 合計 R | その年の中の一番深い DD |', '|---|---|---|---|']
for y in sorted({e['yr'] for e in B}):
    g = sorted([e for e in B if e['yr'] == y], key=lambda e: e['_x']); q = np.cumsum([e['r2'] for e in g]); d_ = (np.maximum.accumulate(np.r_[0, q])[1:] - q).max()
    o.append(f"| {y} | {len(g)} | {q[-1]:+.0f} | {d_:.0f} |")
open(f'{ER}/results/eu21c/review47.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
