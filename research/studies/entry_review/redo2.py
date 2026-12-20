"""Redo 2 (user, 2026-12-20): judge 'late' by how far the DAILY-level trend has run, not by the H4 wave count (an H4 flip inside a long daily
trend is not a new start).  Early in a move the first H1-level correction is fine too.
Daily progress (wave.py): leg start = lowest low since the last D1 close on the other side of D1 SMA20;
  日足_伸び (D1 ATR from the leg low), 日足_日数, 日足_H4押し (confirmed H4 swing lows since the leg low), 日足_M15押し (M15 correction breaks since).
Triggers: E2 M15 stoch (now), E4 M15 correction-TL break (enter after the pullback's own structure breaks), E1 M15 Dow turn.
Stop: P2 (corr. low - 1 ATR(H1)) / H4a (corr. low - 1 ATR(H4)) / early-only H4a.  Exit: H4 trail from +1R.  Every signal.
python3 redo2.py EURUSD"""
import sys, json, itertools, numpy as np, pandas as pd
sys.argv = sys.argv[:2]
import wave_sim as WS
from wave_an import OV
from rvlib import server_to_jst_min
sym = WS.sym
rv = pd.DataFrame(json.load(open('review/data/newea_EURUSD.json'))['trades']); rv['n'] = rv.id.str[1:].astype(int)
LOOK = {8, 9, 11, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25}; rv = rv[rv.n <= 25]; RVK = {(t, s): n in LOOK for t, s, n in zip(rv.t, rv.s, rv.n)}
FS = {}
for trg, f in (('E2', f'{sym}_wave.pkl'), ('E4', f'{sym}_wave_E4.pkl'), ('E1', f'{sym}_wave_E1.pkl')):
    F = pd.read_pickle(f).sort_values('t').reset_index(drop=True)
    F['重なり'] = F[OV].sum(axis=1); F['重なり2'] = (F.H4水平線 | F.日足水平線).astype(int) + F.H4MA.astype(int) + F.H4確立TL.astype(int) + F.フィボ.astype(int)
    F['tj'] = server_to_jst_min(pd.DatetimeIndex(F.te)); FS[trg] = F
CACHE = {}
def sim(trg, X, stop):
    out = []
    for r in X.itertuples():
        sn = stop if stop in ('P2', 'H4a', 'P2w') else ('H4a' if r.日足_H4押し <= 1 else 'P2')
        key = (trg, r.t, r.s, sn)
        if key not in CACHE: CACHE[key] = WS.run(X[X.index == r.Index], 'now', sn, 'X3', 'multi')
        out += CACHE[key]
    return pd.DataFrame(out)
def ev(name, trg, mask, stop='P2'):
    F = FS[trg]; X = F[mask]; S = sim(trg, X, stop)
    if len(S) < 10: return None
    r = S.sort_values('te').R.values; eq = r.cumsum(); p = [S.R[(S.te >= a) & (S.te < b)].sum() for a, b in (('2019', '2021-12-01'), ('2021-12-01', '2024-07-01'), ('2024-07-01', '2027'))]
    I = S[S.in_win]; k = [RVK.get((t, s)) for t, s in zip(X.tj, X.s)] if trg == 'E2' else []
    return dict(入り=trg, 条件=name, 損切り=stop, 回数_年=round(len(S) / 7.5, 1), 精度=round(I.ok.mean() * 100), 遅れ=round(I.late.mean() * 100), 勝率=round((r > 0).mean() * 100),
                平均R=round(r.mean(), 2), 合計R=round(r.sum(), 1), 最大DD=round((np.maximum.accumulate(eq) - eq).max(), 1), 期=' / '.join(f'{v:+.0f}' for v in p), 最低期=round(min(p), 1),
                良い残=sum(1 for v in k if v is False) if k else '', 気になる残=sum(1 for v in k if v is True) if k else '')
if __name__ == '__main__':
    pd.set_option('display.width', 260); pd.set_option('display.max_rows', 300)
    E2 = FS['E2']
    print('■ 日足の進み具合ごとの精度・遅れ（M15ストキャス、波・押しの条件なし、重なり≥2）')
    for c, bins in (('日足_H4押し', [-1, 0, 1, 2, 3, 5, 99]), ('日足_伸び', [-9, 1, 2, 3, 4, 6, 99]), ('日足_M15押し', [-1, 1, 3, 5, 8, 99]), ('日足_日数', [-1, 5, 10, 20, 40, 999])):
        X = E2[E2.重なり >= 2].copy(); X['b'] = pd.cut(X[c], bins)
        print(c, X[X.in_win].groupby('b', observed=True).agg(n=('ok', 'size'), 精度=('ok', lambda v: round(v.mean() * 100)), 遅れ=('late', lambda v: round(v.mean() * 100))).T.to_string())
    rows = [ev('今（波≤3・押し≤2・重なり≥2）', 'E2', (E2.H4番目 <= 3) & (E2.押し回数 <= 2) & (E2.重なり >= 2), 'H4a' if False else 'P2')]
    for trg in ('E2', 'E4', 'E1'):
        F = FS[trg]
        for ov, om in (('重なり≥2', F.重なり >= 2), ('重なり2≥2', F.重なり2 >= 2), ('重なり≥1', F.重なり >= 1)):
            for nm, dm in [(f'日足H4押し≤{k}', F.日足_H4押し <= k) for k in (1, 2, 3)] + [(f'日足伸び≤{x}', F.日足_伸び <= x) for x in (2, 3, 4)] + \
                          [(f'日足M15押し≤{k}', F.日足_M15押し <= k) for k in (2, 4)] + [('日足H4押し≤2&伸び≤3', (F.日足_H4押し <= 2) & (F.日足_伸び <= 3))]:
                for stop in ('P2', 'early'):
                    x = ev(f'{nm}・{ov}', trg, dm & om, stop)
                    if x: rows.append(x)
    D = pd.DataFrame(rows); D.to_pickle(f'{sym}_redo2.pkl')
    print('\n■ 3期間すべてプラス、合計R順'); print(D[D.最低期 > 0].sort_values('合計R', ascending=False).head(25).to_string(index=False))
    print('\n■ 精度順（年3回以上・3期間プラス）'); print(D[(D.最低期 > 0) & (D.回数_年 >= 3)].sort_values(['精度', '平均R'], ascending=False).head(15).to_string(index=False))
