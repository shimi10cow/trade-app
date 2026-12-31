# 12/31 review44: あなた「波が進んだ時（1 時間でも 4 時間でも）、その先で 1 時間足の TL だけで入ってるやつは成績が悪いと思う、それを切りたい。あと水平線（H1 の終値で割れたやつ）も切りたい。最初に区切ったマスでどれだけ変わるか見たい」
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
tlh1 = lambda e: all(k.startswith('推進TL') and k.endswith('H1') for k in e['kinds'])
h1n = lambda e: own(e, 'H1').get('n') or 0
CUT = {'A1 H1 の TL だけ × H1 5 波以上': lambda e: tlh1(e) and h1n(e) >= 5, 'A2 H1 の TL だけ × H4 6 波': lambda e: tlh1(e) and n4(e) == 6,
       'A3 H1 の TL だけ × （H1 5 波以上 か H4 6 波）': lambda e: tlh1(e) and (h1n(e) >= 5 or n4(e) == 6), 'B 水平線を H1 の終値で越えた': lambda e: e['_n'] > 0}
CUT['A3 ＋ B'] = lambda e: CUT['A3 H1 の TL だけ × （H1 5 波以上 か H4 6 波）'](e) or CUT['B 水平線を H1 の終値で越えた'](e)
CUT['A1 ＋ B'] = lambda e: CUT['A1 H1 の TL だけ × H1 5 波以上'](e) or CUT['B 水平線を H1 の終値で越えた'](e)
L2 = [e for e in E if n4(e) in (4, 6)]; L3 = [e for e in L2 if e['ma'].get('x') and e['pbn'] >= 2]
p2 = lambda g: 100 * np.mean([e['mfe'] >= 2 for e in g]) if g else 0
def a2(g):
    g = [e for e in g if e['r2'] is not None]
    if not g: return '—'
    ex = sorted(g, key=lambda e: e['te'] + X2h[(e['_s'], e['te'], e['v'])]); eq = np.cumsum([e['r2'] for e in ex]); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    return f"{sum(e['r2'] for e in g):+.0f}R・{np.mean([e['r2'] for e in g]):+.2f}・DD {dd:.0f}R"
def half(g): return f"{p2([e for e in g if e['yr'] <= 2014]):.0f}%・{p2([e for e in g if e['yr'] > 2014]):.0f}%"
o = ['# 2 つのカットで、土台と枝がどれだけ変わるか', '', '土台＝H4 が自分の向きの 4 波か 6 波（カット 1 の後）。枝＝土台 × H1 の 20・75 クロス済み × 押し 2 回目以上。A2 は枝だけ（AUDUSD は計算していない）。', '']
for nm, keep in (('今の 6 通貨', lambda e: e['_s'] in NOW6), ('FX 11 通貨', lambda e: True)):
    for lab, L in (('土台', L2), ('枝', L3)):
        LL = [e for e in L if keep(e)]
        o += [f'## {nm}・{lab}（{len(LL)} 件・2R {p2(LL):.0f}%）', '', '| カット | 外れる件数 | 外れた組の 2R | 残り件数 | 残りの 2R | 残りの前半・後半 | 残りの A2（合計・1 件・DD） |', '|---|---|---|---|---|---|---|']
        o.append(f"| なし | 0 | — | {len(LL)} | {p2(LL):.0f}% | {half(LL)} | {a2(LL) if lab == '枝' else '—'} |")
        for cn, f in CUT.items():
            out = [e for e in LL if f(e)]; rest = [e for e in LL if not f(e)]
            o.append(f"| {cn} | {len(out)} | {p2(out):.0f}% | {len(rest)} | {p2(rest):.0f}% | {half(rest)} | {a2(rest) if lab == '枝' else '—'} |")
        o.append('')
open(f'{ER}/results/eu21c/review44.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
