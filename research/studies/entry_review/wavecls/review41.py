# 12/31 review41: あなた「H1 の実体もそうやし、抜けの大きさもそうやし、時間もちょっと考えたい。実体で抜けてる時間、2 時間分なのかとか」→ results/eu21c/review41.md（読むだけ）。review40（WIN=touch）を H1 で：触れた所〜入るまでの H1 の足（終値の時刻が触れた後〜入るまで）。
#  ① H1 の終値で越えた本数（＝時間）② H1 の終値で越えた深さ（ATR4）③ 続けて越えた一番長い本数。水平線が複数あれば ① が一番多い線。
# (from review40) 12/31 review40: あなた「その方針で、水平線をどれくらい割ったらダメかを 3 つ見てほしい。全体で見るのと、ある程度エッジがある所でも機能しているか、の 2 点。通貨は全部でなくていい、傾向が見える数で」
#  → results/eu21c/review40.md（読むだけ）。今の 6 通貨。根拠に水平線がある入りだけ（水平線が複数あれば一番割られている線）。
#  3 つ：① ヒゲで越えた深さ（ATR4）② 実体（M15 の終値）で越えた深さ（ATR4）③ 越えていた時間（M15 の終値が線の向こうにあった本数 × 15 分）。
#  WIN=touch：触れた 1 時間前〜入るまで（12/31 見つけた：24 時間ではネック・出入口・前の高値が抜ける前の時間を拾ってしまう）。
#  見る時間：触れる前 24 時間〜入るまで（線を割ってから戻ってきて触れた形を拾うため）。
#  全体＝段 0（全部の入り、カット 1 の後）、エッジがある所＝段 2（土台 H4 4・6 波）。参考に段 3（枝、A2 も）。物差し：2R に届いた割合・tr（+2 / −1）。
import sys, os, json, numpy as np, pandas as pd; WIN = os.environ.get('WIN', '24h'); sys.argv = sys.argv[:1] + ['0']
ER = '/home/user/trade-app/research/studies/entry_review'; SP = '/tmp/claude-0/s/784052288241/scratchpad'
exec(open(f'{ER}/wavecls/review17.py').read().split("BASE = ")[0].replace("('AUDUSD', 'au21c'), ", "").replace("('GBPJPY', 'gj21')]", "('GBPJPY', 'gj21'), ('USDCHF', 'uf21')]"))
sys.path.insert(0, SP); from rvlib import server_to_jst_min
n4 = lambda e: own(e, 'H4').get('n') or 0
SIX = {'AUDJPY': 'AUDJPY', 'GBPJPY': 'GBPJPY', 'ユーロドル': 'EURUSD', 'CADJPY': 'CADJPY', 'EURJPY': 'EURJPY', 'USDCHF': 'USDCHF'}
X2 = {(s, te, v): r for s, te, v, r, *_ in json.load(open(f'{ER}/results/eu21c/exit1.json'))['A2']}
E = []
for nm, sym in SIX.items():
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); Xb = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(Xb.index)) + 60); H, L, C = Xb.h.values, Xb.l.values, Xb.c.values
    for e in AL:
        if e['_s'] != nm: continue
        hz = [g['p'] for g in e.get('gx') or [] if 'p1' not in g and 'p' in g]
        if not hz: continue
        v, a4 = e['v'], e['a4']; a = MJ.searchsorted(e['t0'], 'right'); b = MJ.searchsorted(e['te'], 'right')
        if b <= a: continue
        ext = L[a:b] if v > 0 else H[a:b]; best = None
        for p in hz:
            x = (-v * (C[a:b] - p)) > 0; bd = float((-v * (C[a:b] - p)).max() / a4); nb = int(x.sum()); run = cur = 0
            for y in x: cur = cur + 1 if y else 0; run = max(run, cur)
            if best is None or (nb, bd) > best[:2]: best = (nb, bd, run)
        e['_n'], e['_b'], e['_r'] = best; e['r2'] = X2.get((nm, e['te'], e['v'])); E.append(e)
L0 = E; L2 = [e for e in E if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
tr = lambda g: np.mean([2 if e['mfe'] >= 2 else -1 for e in g]) if g else 0
BINS = {'_n': ('① H1 の終値で越えた本数（＝時間）', [(-1, 0, '0 本'), (0, 1, '1 本'), (1, 2, '2 本'), (2, 4, '3〜4 本'), (4, 99, '5 本以上')]),
        '_b': ('② H1 の終値で越えた深さ（ATR4）', [(-9, 0, '越えていない'), (0, 0.1, '0〜0.1'), (0.1, 0.25, '0.1〜0.25'), (0.25, 0.5, '0.25〜0.5'), (0.5, 99, '0.5 より上')]),
        '_r': ('③ 続けて越えた一番長い本数', [(-1, 0, '0 本'), (0, 1, '1 本'), (1, 2, '2 本続けて'), (2, 99, '3 本以上続けて')])}
o = ['# 水平線を H1 の実体でどれぐらい割ったら駄目か（6 通貨、根拠に水平線がある入り）', '', '見る足：触れた後〜入るまでに終値が出た H1 の足。', '',
     f'段 0（全体）{len(L0)} 件・2R {p2(L0):.0f}%　／　段 2（土台）{len(L2)} 件・2R {p2(L2):.0f}%・tr {tr(L2):+.2f}　／　段 3（枝）{len(L3)} 件・2R {p2(L3):.0f}%', '',
     '触れてから入るまでの H1 の本数（参考）：段 2 の真ん中 ' + str(int(np.median([(e['te'] - e['t0']) / 60 for e in L2]))) + ' 時間。', '']
for k, (nm, bins) in BINS.items():
    o += [f'## {nm}', '', '| 組 | 段 0 件数・2R | 段 2 件数 | 段 2 2R | 段 2 tr | 段 2 前半・後半 | 段 3 件数・2R・A2 |', '|---|---|---|---|---|---|---|']
    for lo, hi, lab in bins:
        f = lambda e: lo < e[k] <= hi; g0 = [e for e in L0 if f(e)]; g = [e for e in L2 if f(e)]
        a = [e for e in g if e['yr'] <= 2014]; b = [e for e in g if e['yr'] > 2014]; g3 = [e for e in L3 if f(e)]; r3 = [e['r2'] for e in g3 if e['r2'] is not None]
        o.append(f"| {lab} | {len(g0)}・{p2(g0):.0f}% | {len(g)} | {p2(g):.0f}% | {tr(g):+.2f} | {p2(a):.0f}%・{p2(b):.0f}% | {len(g3)}・{p2(g3):.0f}%・{np.mean(r3) if r3 else 0:+.2f} |")
    o.append('')
o += ['## 本数 × 深さ（段 2 の 2R、件数）', '', '| 本数 ＼ 深さ | 0〜0.1 | 0.1〜0.25 | 0.25 より上 |', '|---|---|---|---|']
for lo, hi, lab in BINS['_n'][1][1:]:
    c = []
    for dl, dh in ((0, 0.1), (0.1, 0.25), (0.25, 99)):
        g = [e for e in L2 if lo < e['_n'] <= hi and dl < e['_b'] <= dh]; c.append(f"{p2(g):.0f}%（{len(g)}）" if g else '—')
    o.append(f'| {lab} | ' + ' | '.join(c) + ' |')
open(f'{ER}/results/eu21c/review41.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
