# 12/31 review41b: あなた「OK、1（11 通貨で同じ向きか）に進んでいい。TL の割れと水平線の割れは違う可能性があるから、データを見てから考えよう」→ results/eu21c/review41b.md。FX 11 通貨（捨てた 5 通貨も）。通貨ごとに、H1 の終値で越えていない・越えた の 2 つ。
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
ok = lambda e: e['_n'] == 0
def cell(g):
    a = [e for e in g if ok(e)]; b = [e for e in g if not ok(e)]
    return f"{p2(a):.0f}%（{len(a)}）・{p2(b):.0f}%（{len(b)}）", p2(a) - p2(b), len(b)
o = ['# 水平線を H1 の終値で越えたか：FX 11 通貨（根拠に水平線がある入り）', '', '各欄：越えていない 2R（件数）・越えた 2R（件数）。差＝越えていない − 越えた（ポイント）。', '']
for nm, L in (('段 0 全体', L0), ('段 2 土台', L2), ('段 3 枝', L3)):
    c, d, _ = cell(L); c6, d6, _ = cell([e for e in L if e['_s'] in NOW6]); c5, d5, _ = cell([e for e in L if e['_s'] not in NOW6])
    o.append(f'- {nm}：11 通貨 {c}（差 {d:+.0f}）　今の 6 通貨 {c6}（差 {d6:+.0f}）　捨てた 5 通貨 {c5}（差 {d5:+.0f}）')
o += ['', '| 通貨 | 段 0 | 差 | 段 2 | 差 | 段 3 | 差 |', '|---|---|---|---|---|---|---|']
cnt = {0: 0, 2: 0, 3: 0}
for p in sorted({e['_s'] for e in L0}, key=lambda p: (p not in NOW6, p)):
    r = []
    for k, L in ((0, L0), (2, L2), (3, L3)):
        c, d, nb = cell([e for e in L if e['_s'] == p]); r += [c, f'{d:+.0f}']; cnt[k] += d > 0
    o.append(f"| {p}{'' if p in NOW6 else '（捨てた）'} | " + ' | '.join(r) + ' |')
o += ['', f"越えていない方が良かった通貨の数：段 0 {cnt[0]}/11・段 2 {cnt[2]}/11・段 3 {cnt[3]}/11。"]
open(f'{ER}/results/eu21c/review41b.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
