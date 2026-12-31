# 12/31 review42: あなた「TL も測る」→ results/eu21c/review42.md。review41b と同じ見方を TL で：根拠に TL がある入り。TL の値段は H1 の足ごとに動かす
#  （その線の時間足の本数で線形、週末は数えない。cand_v7 の lv_at と同じ考え）。H1 の終値がその時の線の値段の向こうに閉じたか。TL が複数あれば越えた本数が一番多い線。
#  確かめ：1 本だけの TL の入りで、触れた時の線の値段が e['lv'] と合うか（ずれの真ん中を ATR4 で出す）。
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
E = []; CHK = []
BLM = {'H1': 60, 'H4': 240, 'D1': 1440}
for nm, sym in SIX.items():
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); Xb = m.resample('1h').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(Xb.index)) + 60); C = Xb.c.values
    TFJ = {'H1': MJ}
    for tf, r in (('H4', '4h'), ('D1', '1D')): TFJ[tf] = np.asarray(server_to_jst_min(pd.DatetimeIndex(m.resample(r).agg({'c': 'last'}).dropna().index)) + BLM[tf])
    for e in AL:
        if e['_s'] != nm: continue
        tls = [g for g in e.get('gx') or [] if 'p1' in g]
        if not tls: continue
        v, a4 = e['v'], e['a4']; a = MJ.searchsorted(e['t0'], 'right'); b = MJ.searchsorted(e['te'], 'right'); best = None
        for g in tls:
            tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'; J = TFJ[tf]
            ka, kb = J.searchsorted(g['t1'] + BLM[tf]), J.searchsorted(g['t2'] + BLM[tf]); sl = (g['p2'] - g['p1']) / max(1, kb - ka)
            lvf = lambda t: g['p1'] + sl * ((J.searchsorted(t, 'right') - 1) - ka)
            if len(tls) == 1: CHK.append(abs(lvf(e['t0']) - e['lv']) / a4)
            if b <= a: x = np.zeros(0, bool); dep = np.zeros(0)
            else:
                lv = np.array([lvf(t) for t in MJ[a:b]]); dep = -v * (C[a:b] - lv) / a4; x = dep > 0
            nb = int(x.sum()); bd = float(dep.max()) if len(dep) else -9; run = cur = 0
            for y in x: cur = cur + 1 if y else 0; run = max(run, cur)
            if best is None or (nb, bd) > best[:2]: best = (nb, bd, run)
        e['_n'], e['_b'], e['_r'] = best; e['_hz'] = any('p1' not in g for g in e['gx']); e['r2'] = X2.get((nm, e['te'], e['v'])); E.append(e)
print('線の値段のずれ（1 本の TL、ATR4）：真ん中', round(float(np.median(CHK)), 3), ' 9 割', round(float(np.quantile(CHK, 0.9)), 3), len(CHK))
L0 = E; L2 = [e for e in E if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
ok = lambda e: e['_n'] == 0
def cell(g):
    a = [e for e in g if ok(e)]; b = [e for e in g if not ok(e)]
    return f"{p2(a):.0f}%（{len(a)}）・{p2(b):.0f}%（{len(b)}）", p2(a) - p2(b), len(b)
o = ['# TL を H1 の終値で越えたか：FX 11 通貨（根拠に TL がある入り）', '', '各欄：越えていない 2R（件数）・越えた 2R（件数）。差＝越えていない − 越えた（ポイント）。', '']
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
o += ['', '## TL だけが根拠の入り（水平線なし）', '']
for nm, L in (('段 0 全体', L0), ('段 2 土台', L2), ('段 3 枝', L3)):
    c, d, _ = cell([e for e in L if not e['_hz']]); c6, d6, _ = cell([e for e in L if not e['_hz'] and e['_s'] in NOW6])
    o.append(f'- {nm}：11 通貨 {c}（差 {d:+.0f}）　今の 6 通貨 {c6}（差 {d6:+.0f}）')
o += ['', '## 段 2・段 3 の本数と深さ（11 通貨）', '', '| 組 | 段 2 件数・2R | 段 3 件数・2R・A2 |', '|---|---|---|']
for lab, f in (('0 本', lambda e: e['_n'] == 0), ('1 本', lambda e: e['_n'] == 1), ('2 本', lambda e: e['_n'] == 2), ('3 本以上', lambda e: e['_n'] >= 3), ('越えた・深さ 0〜0.1', lambda e: e['_n'] > 0 and e['_b'] <= 0.1), ('越えた・深さ 0.1〜0.25', lambda e: e['_n'] > 0 and 0.1 < e['_b'] <= 0.25), ('越えた・深さ 0.25 より上', lambda e: e['_n'] > 0 and e['_b'] > 0.25)):
    g2 = [e for e in L2 if f(e)]; g3 = [e for e in L3 if f(e)]; r3 = [e['r2'] for e in g3 if e['r2'] is not None]
    o.append(f"| {lab} | {len(g2)}・{p2(g2):.0f}% | {len(g3)}・{p2(g3):.0f}%・{np.mean(r3) if r3 else 0:+.2f} |")
o += ['', f"越えていない方が良かった通貨の数：段 0 {cnt[0]}/11・段 2 {cnt[2]}/11・段 3 {cnt[3]}/11。"]
open(f'{ER}/results/eu21c/review42.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
