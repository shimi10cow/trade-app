# 12/31 review40: あなた「その方針で、水平線をどれくらい割ったらダメかを 3 つ見てほしい。全体で見るのと、ある程度エッジがある所でも機能しているか、の 2 点。通貨は全部でなくていい、傾向が見える数で」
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
    m = pd.read_pickle(f'{SP}/{sym}_long_server.pkl'); Xb = m.resample('15min').agg({'h': 'max', 'l': 'min', 'c': 'last'}).dropna()
    MJ = np.asarray(server_to_jst_min(pd.DatetimeIndex(Xb.index)) + 15); H, L, C = Xb.h.values, Xb.l.values, Xb.c.values
    for e in AL:
        if e['_s'] != nm: continue
        hz = [g['p'] for g in e.get('gx') or [] if 'p1' not in g and 'p' in g]
        if not hz: continue
        v, a4 = e['v'], e['a4']; a = MJ.searchsorted(e['t0'] - (1440 if WIN == '24h' else 60)); b = MJ.searchsorted(e['te'], 'right')
        if b <= a: continue
        ext = L[a:b] if v > 0 else H[a:b]; best = None
        for p in hz:
            wk = float((-v * (ext - p)).max() / a4); bd = float((-v * (C[a:b] - p)).max() / a4); tm = float(((-v * (C[a:b] - p)) > 0).sum() * 0.25)
            if best is None or wk > best[0]: best = (wk, bd, tm)
        e['_w'], e['_b'], e['_t'] = best; e['r2'] = X2.get((nm, e['te'], e['v'])); E.append(e)
L0 = E; L2 = [e for e in E if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
tr = lambda g: np.mean([2 if e['mfe'] >= 2 else -1 for e in g]) if g else 0
BINS = {'_w': ('① ヒゲで越えた深さ（ATR4）', [(-9, 0, '越えていない'), (0, 0.1, '0〜0.1'), (0.1, 0.25, '0.1〜0.25'), (0.25, 0.5, '0.25〜0.5'), (0.5, 1, '0.5〜1'), (1, 99, '1 より上')]),
        '_b': ('② 実体（M15 の終値）で越えた深さ（ATR4）', [(-9, 0, '越えていない'), (0, 0.1, '0〜0.1'), (0.1, 0.25, '0.1〜0.25'), (0.25, 0.5, '0.25〜0.5'), (0.5, 1, '0.5〜1'), (1, 99, '1 より上')]),
        '_t': ('③ 越えていた時間（M15 の終値が線の向こうにあった合計）', [(-1, 0, '0（終値では越えていない）'), (0, 1, '15 分〜1 時間'), (1, 3, '1〜3 時間'), (3, 6, '3〜6 時間'), (6, 12, '6〜12 時間'), (12, 99, '12 時間より長い')])}
o = ['# 水平線をどれぐらい割ったら駄目か（6 通貨、根拠に水平線がある入り）', '',
     '見る時間：' + ('触れる前 24 時間〜入るまで（注意：ネック・出入口・前の高値は、抜ける前の時間が入ってしまう）' if WIN == '24h' else '触れた 1 時間前〜入るまで（線に戻ってきて触れた後に、どれだけ割ったか）') + '。水平線が複数あれば、一番深く割られた線で数える。', '',
     f'段 0（全体）{len(L0)} 件・2R {p2(L0):.0f}%・tr {tr(L0):+.2f}　／　段 2（土台）{len(L2)} 件・2R {p2(L2):.0f}%・tr {tr(L2):+.2f}　／　段 3（枝）{len(L3)} 件・2R {p2(L3):.0f}%', '']
for k, (nm, bins) in BINS.items():
    o += [f'## {nm}', '', '| 組 | 段 0 件数 | 段 0 2R | 段 0 tr | 段 0 前半・後半 | 段 2 件数 | 段 2 2R | 段 2 tr | 段 2 前半・後半 | 段 3 件数・2R・A2 |', '|---|---|---|---|---|---|---|---|---|---|']
    for lo, hi, lab in bins:
        f = lambda e: lo < e[k] <= hi
        c = []
        for LL in (L0, L2):
            g = [e for e in LL if f(e)]; a = [e for e in g if e['yr'] <= 2014]; b = [e for e in g if e['yr'] > 2014]
            c.append(f"{len(g)} | {p2(g):.0f}% | {tr(g):+.2f} | {p2(a):.0f}%・{p2(b):.0f}%")
        g3 = [e for e in L3 if f(e)]; r3 = [e['r2'] for e in g3 if e['r2'] is not None]
        o.append(f"| {lab} | {c[0]} | {c[1]} | {len(g3)}・{p2(g3):.0f}%・{np.mean(r3) if r3 else 0:+.2f} |")
    o.append('')
o += ['## ①と③を合わせて（段 0・段 2 の 2R、件数）', '', '| ヒゲの深さ ＼ 越えていた時間 | 0 | 15 分〜3 時間 | 3 時間より長い |', '|---|---|---|---|']
for lo, hi, lab in BINS['_w'][1]:
    c = []
    for tlo, thi in ((-1, 0), (0, 3), (3, 99)):
        g0 = [e for e in L0 if lo < e['_w'] <= hi and tlo < e['_t'] <= thi]; g2 = [e for e in L2 if lo < e['_w'] <= hi and tlo < e['_t'] <= thi]
        c.append(f"{p2(g0):.0f}%（{len(g0)}）・{p2(g2):.0f}%（{len(g2)}）" if g0 else '—')
    o.append(f'| {lab} | ' + ' | '.join(c) + ' |')
open(f'{ER}/results/eu21c/review40' + ('' if WIN == '24h' else '_touch') + '.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
