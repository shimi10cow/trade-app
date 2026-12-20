"""Entry / stop variants for the wave-filtered EURUSD signals (wave.py features).  Buy side; sells mirrored (flipped prices).
Entries: now = at the M15 stoch signal;  half = limit halfway back to the correction low (2 days);  stoch2 = next M15 stoch cross from < 20 (2 days)
Stops:   P2 = corr. low - 1.0 ATR(H1);  P2w = corr. low - 2.0 ATR(H1);  H4a = corr. low - 1.0 ATR(H4);  L0 = H4 leg start - 0.3 ATR(H4)
Exits:   X3 = H4 swing trail from +1R;  X1 = H1 swing trail from +1R.   Positions: one = one per side at a time;  multi = every signal.
python3 wave_sim.py SYM -> SYM_wsim.pkl (one row per trade with the signal's features)"""
import sys, numpy as np, pandas as pd
import ctl_entry as CE
sym = CE.sym; n = CE.n; T15 = CE.T15; A1 = CE.A1
F = pd.read_pickle(f'{sym}_wave.pkl').sort_values('t').reset_index(drop=True)
SD = {s: CE.side_data(s) for s in (1, -1)}
SPR = CE.SPREAD[sym]
def fill(r, mode):
    hi, lo, cl, K, D = SD[r.s][:5]; t = r.t
    if mode == 'now': return t, r.en, r.c_lo
    end = min(n - 2, t + 192)
    if mode == 'half':
        lim = r.en - 0.5 * (r.en - r.c_lo)
        for k in range(t + 1, end):
            if lo[k] <= lim: return k, lim, min(r.c_lo, lo[t + 1:k + 1].min())
        return None
    if mode == 'stoch2':
        for k in range(t + 2, end):
            if K[k - 1] < 20 and K[k] > D[k] and K[k - 1] <= D[k - 1]: return k, cl[k] + SPR, min(r.c_lo, lo[t + 1:k + 1].min())
        return None
def stop(r, k, en, clo, sn):
    return {'P2': clo - 1.0 * A1[k], 'P2w': clo - 2.0 * A1[k], 'H4a': clo - 1.0 * r.A4, 'L0': min(r.L0, clo) - 0.3 * r.A4}[sn]
def run(X, mode, sn, xn, pos):
    out = []; busy = {1: -1, -1: -1}
    for r in X.itertuples():
        f = fill(r, mode)
        if f is None: continue
        k0, en, clo = f
        if pos == 'one' and r.t <= busy[r.s]: continue
        hi, lo, cl, sw = SD[r.s][0], SD[r.s][1], SD[r.s][2], SD[r.s][9]; lt, lp = sw[xn]
        sl = stop(r, k0, en, clo, sn); R = en - sl
        if not R > 0: continue
        best = 0; st = sl; k = k0 + 1; end = min(n - 1, k0 + 20 * 96); ex = None
        while k <= end:
            if lo[k] <= st: ex = st; break
            best = max(best, (hi[k] - en) / R)
            if best >= 1.0:
                q = np.searchsorted(lt, T15[k], side='right') - 1
                if q >= 0 and lp[q] < cl[k] and lp[q] > st: st = lp[q]
            k += 1
        if ex is None: ex = cl[min(k, n - 1)]
        busy[r.s] = k
        d = r._asdict(); d.update(mode=mode, stop=sn, exit=xn, pos=pos, R=(ex - en) / R, risk=R * 1e4, R_atr4=R / r.A4, held_h=(k - k0) / 4); out.append(d)
    return out
if __name__ == '__main__':
    X = F[(F.H4番目 <= 3) & (F.押し回数 <= 2)]
    res = []
    for mode in ('now', 'half', 'stoch2'):
        for sn in ('P2', 'P2w', 'H4a', 'L0'):
            for xn in ('X3', 'X1'):
                for pos in ('one', 'multi'): res += run(X, mode, sn, xn, pos)
    W = pd.DataFrame(res); W.to_pickle(f'{sym}_wsim.pkl'); print(sym, 'trades', len(W))
