"""Redo after the user's review of N1-N25 (13 of 25 'look': mostly late / extended, entered in a shallow pullback after a run).
Findings: 7 of 13 'look' were H4-wave-1 by the higher-low count (the count resets after a deeper H4 dip although the trend had run long);
9 of 13 had only 'H4 horizontal + D1 horizontal' as overlap (often the same line counted twice).
New features (buy side; sells mirrored), all known at the signal:
  leg since the last H4 MA20 touch (H4 low <= MA20): 脚_本 = H4 bars since, 脚_伸び = entry - lowest low since then in ATR(H4), 脚_押し = M15 pullbacks since then
  重なり2 = overlap counting H4 / D1 horizontals as one;  非水平 = MA, established TL or fib present
Evaluates rules: precision (time-only, area window) + R (conditional stop: wave-1 -> -1 ATR(H4), else -1 ATR(H1); H4 trail; every signal) + the 25 reviewed trades.
python3 redo.py EURUSD"""
import sys, json, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import wave_sim as WS
from wave_an import OV
from rvlib import server_to_jst_min
CE = WS.CE; m = CE.m; sym = CE.sym; T15 = CE.T15
F = WS.F.copy()
agg = {'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last'}
H4 = m.resample('4h').agg(agg).dropna(); H4['ma20'] = H4.c.rolling(20).mean(); H4['atr'] = CE.atr(H4).values
E = pd.read_pickle(f'{sym}_ctl.pkl').query("tf == 'M15'")
rows = []
for r in F.itertuples():
    T = T15[r.t]; i4 = np.searchsorted(H4.index.values, T, side='right') - 2
    low = H4.l.values if r.s > 0 else -H4.h.values; ma = H4.ma20.values if r.s > 0 else -H4.ma20.values
    touch = np.where(low[:i4 + 1] <= ma[:i4 + 1])[0]; j = touch[-1] if len(touch) else 0
    lo_since = low[j:i4 + 1].min(); en = r.en
    es = E[(E.s == r.s) & (E.te > H4.index.values[j]) & (E.te < T)]
    rows.append(dict(脚_本=i4 - j, 脚_伸び=(en - lo_since) / H4.atr.values[i4], 脚_押し=len(es)))
F = pd.concat([F, pd.DataFrame(rows)], axis=1)
F['水平'] = F.H4水平線 | F.日足水平線; F['非水平'] = F.H4MA | F.H4確立TL | F.フィボ
F['重なり'] = F[OV].sum(axis=1); F['重なり2'] = F.水平.astype(int) + F.H4MA.astype(int) + F.H4確立TL.astype(int) + F.フィボ.astype(int)
F['tj'] = server_to_jst_min(pd.DatetimeIndex(F.te))
F.to_pickle(f'{sym}_redo.pkl')
# reviewed trades
rv = pd.DataFrame(json.load(open('review/data/newea_EURUSD.json'))['trades']); rv['n'] = rv.id.str[1:].astype(int)
LOOK = {8, 9, 11, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25}; rv = rv[rv.n <= 25]; rv['look'] = rv.n.isin(LOOK)
RVK = {(t, s): lk for t, s, lk in zip(rv.t, rv.s, rv.look)}
def sim(X):
    out = []
    for r in X.itertuples():
        d = {}
        for sn in ('P2', 'H4a'): pass
        sn = 'H4a' if r.H4番目 == 1 else 'P2'
        res = WS.run(X[X.index == r.Index], 'now', sn, 'X3', 'multi')
        out += res
    return pd.DataFrame(out)
def ev(name, mask):
    X = F[mask]; S = sim(X)
    if not len(S): return None
    r = S.sort_values('te').R.values; eq = r.cumsum(); p = [S.R[(S.te >= a) & (S.te < b)].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    I = S[S.in_win]; k = [RVK.get((t, s)) for t, s in zip(X.tj, X.s)]
    return dict(条件=name, 回数_年=round(len(S) / 7.5, 1), 精度=round(I.ok.mean() * 100), 勝率=round((r > 0).mean() * 100), 平均R=round(r.mean(), 2), 合計R=round(r.sum(), 1),
                最大DD=round((np.maximum.accumulate(eq) - eq).max(), 1), 期=' / '.join(f'{v:+.0f}' for v in p), 最低期=round(min(p), 1),
                レビュー良い残=sum(1 for v in k if v is False), レビュー気になる残=sum(1 for v in k if v is True))
if __name__ == '__main__':
    base = (F.H4番目 <= 3) & (F.押し回数 <= 2)
    R = [ev('今（波≤3・押し≤2・重なり≥2）', base & (F.重なり >= 2)),
         ev('重なり2≥2（水平は1つ扱い）', base & (F.重なり2 >= 2)),
         ev('水平＋非水平', base & F.水平 & F.非水平)]
    for nb in (1, 2):
        R.append(ev(f'重なり2≥2 ＆ 脚_押し≤{nb}', base & (F.重なり2 >= 2) & (F.脚_押し <= nb)))
        R.append(ev(f'重なり≥2 ＆ 脚_押し≤{nb}', base & (F.重なり >= 2) & (F.脚_押し <= nb)))
    for ex in (2.0, 3.0):
        R.append(ev(f'重なり2≥2 ＆ 脚_伸び≤{ex}', base & (F.重なり2 >= 2) & (F.脚_伸び <= ex)))
    R.append(ev('重なり2≥2 ＆ 深さ≥0.3', base & (F.重なり2 >= 2) & (F.押しの深さ >= 0.3)))
    R.append(ev('重なり≥2 ＆ 深さ≥0.3', base & (F.重なり >= 2) & (F.押しの深さ >= 0.3)))
    pd.set_option('display.width', 250); print(pd.DataFrame([x for x in R if x]).to_string(index=False))
    rvF = F.merge(rv[['t', 's', 'id', 'look']], left_on=['tj', 's'], right_on=['t', 's'])
    print(rvF[['id', 'look', '脚_本', '脚_伸び', '脚_押し', '重なり2', '押しの深さ']].round(2).sort_values('look').to_string(index=False))
