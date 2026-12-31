# 12/31 review43: あなた「水平線は基本 4 時間以上でないと引かない。同じ足で測ってみて。水平線と TL はルールを分けてもいい」→ results/eu21c/review43.md。
#  TL：その線の時間足（H1・H4・日足）の終値で、触れた後〜入るまでに線の向こうに閉じたか。水平線：H4 の終値で同じ。
#  時間足が大きいと、触れてから入るまでに終値が 1 本もないことがある（その本数も出す）。
# (from review42) 12/31 review42: あなた「TL も測る」→ results/eu21c/review42.md。review41b と同じ見方を TL で：根拠に TL がある入り。TL の値段は H1 の足ごとに動かす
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
E = []
BLM = {'H1': 60, 'H4': 240, 'D1': 1440}; RS = {'H1': '1h', 'H4': '4h', 'D1': '1D'}
for nm, sym in SIX.items():
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); TB = {}
    for tf in ('H1', 'H4', 'D1'):
        Y = m.resample(RS[tf]).agg({'c': 'last'}).dropna(); TB[tf] = (np.asarray(server_to_jst_min(pd.DatetimeIndex(Y.index)) + BLM[tf]), Y.c.values)
    for e in AL:
        if e['_s'] != nm or not e.get('gx'): continue
        v, a4 = e['v'], e['a4']; res = {}
        for g in e['gx']:
            if 'p1' in g: tf = 'D1' if 'D1' in g['k'] else 'H1' if 'H1' in g['k'] else 'H4'; kind = 'TL ' + tf
            elif 'p' in g: tf = 'H4'; kind = '水平線'
            else: continue
            J, C = TB[tf]; a = J.searchsorted(e['t0'], 'right'); b = J.searchsorted(e['te'], 'right')
            if 'p1' in g:
                ka, kb = J.searchsorted(g['t1'] + BLM[tf]), J.searchsorted(g['t2'] + BLM[tf]); sl = (g['p2'] - g['p1']) / max(1, kb - ka)
                lv = g['p1'] + sl * (np.arange(a, b) - ka)
            else: lv = np.full(b - a, g['p'])
            dep = -v * (C[a:b] - lv) / a4 if b > a else np.zeros(0)
            r = (int((dep > 0).sum()), b - a, float(dep.max()) if len(dep) else -9)
            if kind not in res or r > res[kind]: res[kind] = r
        if not res: continue
        e['_res'] = res; e['_hz'] = '水平線' in res; e['_tl'] = any(k.startswith('TL') for k in res); e['r2'] = X2.get((nm, e['te'], e['v'])); E.append(e)
L0 = E; L2 = [e for e in E if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
def cell(g, kind):
    g = [e for e in g if kind in e['_res']]; a = [e for e in g if e['_res'][kind][0] == 0]; b = [e for e in g if e['_res'][kind][0] > 0]
    nob = sum(e['_res'][kind][1] == 0 for e in g)
    return f"{p2(a):.0f}%（{len(a)}）・{p2(b):.0f}%（{len(b)}）", p2(a) - p2(b), nob, len(g)
KINDS = [('水平線（H4 の終値）', '水平線', lambda e: True), ('TL H1（H1 の終値）', 'TL H1', lambda e: True), ('TL H4（H4 の終値）', 'TL H4', lambda e: True), ('TL 日足（日足の終値）', 'TL D1', lambda e: True),
         ('TL H1・水平線なし', 'TL H1', lambda e: not e['_hz']), ('TL H4・水平線なし', 'TL H4', lambda e: not e['_hz']), ('TL 日足・水平線なし', 'TL D1', lambda e: not e['_hz'])]
o = ['# 線と同じ時間足の終値で割れたか（FX 11 通貨）', '', '各欄：越えていない 2R（件数）・越えた 2R（件数）。差＝越えていない − 越えた（ポイント）。「終値なし」＝触れてから入るまでにその時間足の終値が 1 本もない入り（越えていない側に入る）。', '']
for lab, kind, f in KINDS:
    o += [f'## {lab}', '', '| 段 | 11 通貨 | 差 | 今の 6 通貨 | 差 | 終値なし | 越えていない方が良い通貨 |', '|---|---|---|---|---|---|---|']
    for nm, L in (('段 0', L0), ('段 2', L2), ('段 3', L3)):
        LL = [e for e in L if f(e)]; c, d, nob, n = cell(LL, kind); c6, d6, _, _ = cell([e for e in LL if e['_s'] in NOW6], kind)
        up = tot = 0
        for p in {e['_s'] for e in LL}:
            _, dp, _, npp = cell([e for e in LL if e['_s'] == p], kind)
            bb = [e for e in LL if e['_s'] == p and kind in e['_res'] and e['_res'][kind][0] > 0]
            if len(bb) >= 5: tot += 1; up += dp > 0
        o.append(f"| {nm} | {c} | {d:+.0f} | {c6} | {d6:+.0f} | {nob}/{n} | {up}/{tot} |")
    o.append('')
open(f'{ER}/results/eu21c/review43.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
