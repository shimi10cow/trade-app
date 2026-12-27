"""Exit study for the EURUSD candidate (wave <= 3, pullbacks <= 2, overlap >= 2, every signal; stop: wave-1 = corr. low - 1 ATR(H4), else corr. low - 1 ATR(H1)).
Trail = latest confirmed swing low (2 bars each side) of the trail timeframe, from +1R; switch the trail timeframe to a lower one once the trade has reached +K R.
Also writes the trade list (real prices, Japan-time minutes) for the review page: review/data/newea_EURUSD.json (exit = the chosen rule).
python3 exit_sim.py EURUSD [chosen rule name]"""
import sys, json, numpy as np, pandas as pd
choice = sys.argv[2] if len(sys.argv) > 2 else None
sys.argv = sys.argv[:2]
import wave_sim as WS
from wave_an import OV
from rvlib import areas, server_to_jst_min
CE = WS.CE; n = CE.n; T15 = CE.T15; sym = CE.sym
F = WS.F.copy(); F['重なり'] = F[OV].sum(axis=1)
X = F[(F.H4番目 <= 3) & (F.押し回数 <= 2) & (F.重なり >= 2)].sort_values('t')
RULES = {'H4のまま': [('X3', 1.0)], 'H1のまま': [('X1', 1.0)], 'M15のまま': [('X2', 1.0)]}
for K in (2, 3, 4, 5):
    RULES[f'H4→H1 (+{K}R)'] = [('X3', 1.0), ('X1', K)]
    RULES[f'H4→M15 (+{K}R)'] = [('X3', 1.0), ('X2', K)]
for K in (3, 5):
    for b in (0.5, 1.0): RULES[f'H4→H1-{b}ATR (+{K}R)'] = [('X3', 1.0), ('X1', K, b)]
for K1, K2 in ((2, 4), (3, 5), (2, 5)):
    RULES[f'H4→H1(+{K1}R)→M15(+{K2}R)'] = [('X3', 1.0), ('X1', K1), ('X2', K2)]
def sim(r, rule):
    hi, lo, cl, sw = WS.SD[r.s][0], WS.SD[r.s][1], WS.SD[r.s][2], WS.SD[r.s][9]
    en = r.en; sn = 'H4a' if r.H4番目 == 1 else 'P2'; sl = WS.stop(r, r.t, en, r.c_lo, sn); R = en - sl
    best = 0; st = sl; k = r.t + 1; end = min(n - 1, r.t + 20 * 96); ex = None
    while k <= end:
        if lo[k] <= st: ex = st; break
        best = max(best, (hi[k] - en) / R)
        cur = [(x, b) for x, K, *bb in [(*z, 0.0) if len(z) == 2 else z for z in rule] for b in [bb[0] if bb else 0.0] if best >= K]
        if cur:
            (tf, buf) = cur[-1]; lt, lp = sw[tf]; q = np.searchsorted(lt, T15[k], side='right') - 1
            if q >= 0:
                v = lp[q] - buf * CE.A1[k]
                if v < cl[k] and v > st: st = v
        k += 1
    if ex is None: ex = cl[min(k, n - 1)]
    return dict(R=(ex - en) / R, k=min(k, n - 1), ex=ex, sl=sl, sn=sn, mfe=best)
rows = []
for nm, rule in RULES.items():
    for r in X.itertuples(): d = sim(r, rule); rows.append(dict(rule=nm, te=r.te, R=d['R'], mfe=d['mfe'], ok=r.ok, in_win=r.in_win))
D = pd.DataFrame(rows)
for K in (3, 5):
    h = D[D.rule == 'H4のまま'].reset_index(drop=True).copy(); o = D[D.rule == f'H4→H1 (+{K}R)'].reset_index(drop=True)
    h['R'] = (h.R + o.R) / 2; h['mfe'] = np.maximum(h.mfe, o.mfe); h['rule'] = f'半分H4・半分H1(+{K}R)'; D = pd.concat([D, h])
def st(Y):
    r = Y.sort_values('te').R.values; eq = r.cumsum(); p = [Y.R[(Y.te >= a) & (Y.te < b)].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    big = Y[Y.mfe >= 5]
    return pd.Series(dict(勝率=round((r > 0).mean() * 100), 平均R=round(r.mean(), 2), 合計R=round(r.sum(), 1), 最大DD=round((np.maximum.accumulate(eq) - eq).max(), 1),
                          期=' / '.join(f'{v:+.0f}' for v in p), 最低期=round(min(p), 1), 伸びた回の取り分=round((big.R / big.mfe).mean() * 100) if len(big) else np.nan, 伸びた回数=len(big)))
pd.set_option('display.width', 250)
S = D.groupby('rule').apply(st).sort_values('合計R', ascending=False); print(f'{sym}  trades {len(X)}'); print(S.to_string())
if choice:
    A = areas(sym); a0 = min(a['a'] for a in A); b0 = max(a['b'] for a in A); out = []
    for r in X.itertuples():
        d = sim(r, RULES[choice]); f = (lambda v: v) if r.s > 0 else (lambda v: -v)
        d2 = sim(r, RULES['H4→H1 (+3R)']); xt2 = int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(T15[d2['k']])]))[0])
        tj = int(server_to_jst_min(pd.DatetimeIndex([r.te]))[0]); xt = int(server_to_jst_min(pd.DatetimeIndex([pd.Timestamp(T15[d['k']])]))[0])
        cls = '期間外' if not (a0 <= tj <= b0) else ('内' if r.ok else ('遅れ' if r.late else '外'))
        flag = []
        if cls in ('外', '遅れ'): flag.append('エリア外' if cls == '外' else 'エリアの後（遅れ）')
        if cls == '内' and d['R'] <= 0: flag.append('エリア内で負け')
        if cls == '期間外' and d['R'] <= 0: flag.append('エリア期間外の負け')
        if d['mfe'] >= 3 and d['R'] < d['mfe'] * 0.4: flag.append(f"伸びたのに取り切れず（最大+{d['mfe']:.1f}R）")
        out.append(dict(id=f'N{len(out) + 1}', t=tj, xt=xt, s=int(r.s), e=round(f(r.en), 5), sl=round(f(d['sl']), 5), x=round(f(d['ex']), 5), R=round(d['R'], 2), x2=round(f(d2['ex']), 5), xt2=xt2, R2=round(d2['R'], 2), mfe=round(d['mfe'], 1),
                        typ='初動（波1）' if r.H4番目 == 1 else f'トレンド中（波{int(r.H4番目)}）', stop='押し安値−1ATR(H4)' if d['sn'] == 'H4a' else '押し安値−1ATR(H1)',
                        area=cls, flag=flag, why=[k for k in OV if getattr(r, k)], wave=int(r.H4番目), pb=int(r.押し回数)))
    json.dump({'rule': choice, 'trades': out}, open(f'review/data/newea_{sym}.json', 'w'), ensure_ascii=False)
    print('wrote', len(out), 'flagged', sum(bool(o['flag']) for o in out))
