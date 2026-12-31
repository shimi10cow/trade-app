# 12/31 review46: あなた「TL を割れてる所でエントリーしてるやつは切ってもいい。エントリー位置が TL を割れてるってこと。見えそう？」→ results/eu21c/review46.md。入る時の値段が、根拠の TL（その線の時間足で引いた値）の向こう側にあるか。枝（カット 1・2 の後）。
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

BLM = {'H1': 60, 'H4': 240, 'D1': 1440}; RS = {'H1': '1h', 'H4': '4h', 'D1': '1D'}
L3 = [e for e in E if n4(e) in (4, 6) and e['ma'].get('x') and e['pbn'] >= 2 and e['_n'] == 0]
for nm, sym in SIX.items():
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); TB = {}
    for tf in ('H1', 'H4', 'D1'):
        Y = m.resample(RS[tf]).agg({'c': 'last'}).dropna(); TB[tf] = np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index)) + BLM[tf])
    for e in L3:
        if e['_s'] != nm: continue
        best = None
        for g in e.get('gx') or []:
            if 'p1' not in g: continue
            tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'; J = TB[tf]
            ka, kb = J.searchsorted(g['t1'] + BLM[tf]), J.searchsorted(g['t2'] + BLM[tf]); sl = (g['p2'] - g['p1']) / max(1, kb - ka)
            lv = g['p1'] + sl * ((J.searchsorted(e['te'], 'right') - 1) - ka); d = -e['v'] * (e['px'] - lv) / e['a4']
            if best is None or d > best[0]: best = (d, tf)
        e['_ep'] = best
T = [e for e in L3 if e.get('_ep')]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
ar = lambda g: (lambda x: f"{np.mean(x):+.2f}（{sum(x):+.0f}R）" if x else '—')([e['r2'] for e in g if e['r2'] is not None])
BK = [('割れていない（線より手前）', lambda d: d <= 0), ('0〜0.1 ATR4 向こう', lambda d: 0 < d <= 0.1), ('0.1〜0.25', lambda d: 0.1 < d <= 0.25), ('0.25〜0.5', lambda d: 0.25 < d <= 0.5), ('0.5 より向こう', lambda d: d > 0.5)]
o = ['# 入る時の値段が、根拠の TL の向こう側にあるか（枝、カット 1・2 の後）', '', '根拠に TL がある入りだけ。TL が何本かある時は、一番深く割れている線で見る。A2 は 10 通貨分。', '']
for lab, keep in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True), ('捨てた 5 通貨', lambda e: e['_s'] not in NOW6)):
    G = [e for e in T if keep(e)]
    o += [f'## {lab}（{len(G)} 件）', '', '| 入る値段の位置 | 件数 | 2R | 前半・後半 | A2 1 件（合計） | H1・H4・日足の線 |', '|---|---|---|---|---|---|']
    for bn, f in BK:
        g = [e for e in G if f(e['_ep'][0])]
        o.append(f"| {bn} | {len(g)} | {p2(g):.0f}% | {p2([e for e in g if e['yr'] <= 2014]):.0f}%・{p2([e for e in g if e['yr'] > 2014]):.0f}% | {ar(g)} | {sum(e['_ep'][1]=='H1' for e in g)}・{sum(e['_ep'][1]=='H4' for e in g)}・{sum(e['_ep'][1]=='D1' for e in g)} |")
    o.append('')
open(f'{ER}/results/eu21c/review46.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
