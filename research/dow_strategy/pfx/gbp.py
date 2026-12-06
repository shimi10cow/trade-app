"""Market character per pair (2016-10..2026-10): why GBP pairs fail with trend EAs."""
import sys, zipfile
import numpy as np, pandas as pd
import run_p
from mt5_ea.live.core import Frames
SYMS = ['EURUSD', 'USDJPY', 'AUDJPY', 'CHFJPY', 'EURJPY', 'CADJPY', 'GBPJPY', 'GBPUSD', 'AUDUSD', 'USDCAD', 'USDCHF']

def load(sym):
    if sym in ('EURUSD', 'USDJPY'):
        d = pd.read_csv(run_p.ROOT / f'research/datasets/raw/m5/{sym}_M5.csv.gz', usecols=[0, 1, 2, 3, 4]); d.columns = ['t', 'o', 'h', 'l', 'c']; d['t'] = pd.to_datetime(d.t)
    else:
        z = zipfile.ZipFile(run_p.ZIP[sym]); d = pd.read_csv(z.open(z.namelist()[0])); d.columns = ['sym', 'd', 'tm', 'o', 'h', 'l', 'c', 'v']
        d['t'] = pd.to_datetime(d.d.astype(str) + d.tm.astype(str).str.zfill(4), format='%Y%m%d%H%M')
    d = d[(d.t >= '2016-01-01') & (d.t < '2026-10-20')]
    m = d.set_index('t')[['o', 'h', 'l', 'c']].resample('15min').agg(dict(o='first', h='max', l='min', c='last')).dropna().reset_index()
    if sym.endswith('JPY'):
        for z in 'ohlc': m[z] /= 100
    return m

def bars(m, r):
    return m.set_index('t').resample(r).agg(dict(o='first', h='max', l='min', c='last')).dropna().reset_index()

def atr(b, n=14):
    pc = b.c.shift(); return np.maximum(b.h - b.l, np.maximum((b.h - pc).abs(), (b.l - pc).abs())).rolling(n).mean()

def main(sym):
    m = load(sym); h1 = bars(m, '1h'); h4 = bars(m, '4h'); h1 = h1[h1.t >= '2016-10-20'].reset_index(drop=True)
    a1 = atr(h1).to_numpy(); c = h1.c.to_numpy(); hi = h1.h.to_numpy(); lo = h1.l.to_numpy(); o = h1.o.to_numpy(); n = len(h1)
    r = np.diff(np.log(c)); vr = lambda k: np.var(np.log(c[k::k][1:] / c[k::k][:-1])) / (k * np.var(r))
    v4 = np.diff(np.log(h4.c.to_numpy())); vr4 = np.var(np.log(h4.c.to_numpy()[6::6][1:] / h4.c.to_numpy()[6::6][:-1])) / (6 * np.var(v4))
    # breakout of the 24-bar high/low by close: move after 24 / 72 bars (ATR), and false breaks (back inside within 3 bars)
    H24 = pd.Series(hi).rolling(24).max().shift(1).to_numpy(); L24 = pd.Series(lo).rolling(24).min().shift(1).to_numpy()
    bo = []; fb = []
    last = -999
    for i in range(30, n - 73):
        s = 1 if c[i] > H24[i] else -1 if c[i] < L24[i] else 0
        if not s or i - last < 6 or not np.isfinite(a1[i]): continue
        last = i; lvl = H24[i] if s == 1 else L24[i]
        bo.append(((c[i + 24] - c[i]) * s / a1[i], (c[i + 72] - c[i]) * s / a1[i]))
        fb.append(any((c[i + k] - lvl) * s < 0 for k in (1, 2, 3)))
    bo = np.array(bo)
    # after a big run (>= 3 ATR in 12 bars): next 24 bars
    run = (c[12:] - c[:-12]); mr = []
    for i in range(12, n - 25, 6):
        if not np.isfinite(a1[i]): continue
        x = (c[i] - c[i - 12]) / a1[i]
        if abs(x) >= 3: mr.append((c[i + 24] - c[i]) * np.sign(x) / a1[i])
    # pullback depth: after the 24-bar high break, how deep is the next pullback (fraction of the 24-bar range) before a new high (within 48 bars)
    wick = np.nanmedian(((hi - lo) - np.abs(c - o)) / np.where(hi - lo > 0, hi - lo, np.nan))
    spike = np.nanmean((hi - lo) > 3 * a1)
    cost = run_p.PIPS.get(sym, 1.2) * 1e-4 / np.nanmedian(a1)
    # H1 Dow reversals from the live engine: share that run 2 ATR before going 1 ATR back
    F = Frames(m, '2016-10-20'); C1 = pd.DatetimeIndex(F.C1); h1f = F.h1; A1f = atr(h1f).to_numpy(); hf, lf = h1f.h.to_numpy(), h1f.l.to_numpy(); ok = []
    for e in F.R1['events']:
        if e.get('machine') != 'major' or e['action'] != 'REVERSAL': continue
        k = e['idx']; s = 1 if e['to'] == 'up' else -1; a = A1f[k]; px = h1f.c.iat[k]
        if not np.isfinite(a) or k + 49 >= len(h1f): continue
        res = None
        for j in range(k + 1, k + 49):
            if s * ((hf[j] if s == 1 else lf[j]) - px) >= 2 * a: res = 1; break
            if s * ((lf[j] if s == 1 else hf[j]) - px) <= -1 * a: res = 0; break
        if res is not None: ok.append(res)
    four = []
    for e in F.R4['events']:
        if e.get('machine') != 'major' or e['action'] != 'REVERSAL': continue
        four.append(e['idx'])
    yrs = (h1.t.iat[-1] - h1.t.iat[0]).days / 365
    out = dict(通貨=sym, 分散比H1x24=round(vr(24), 3), 分散比H4x6=round(vr4, 3), ブレイク24本後=round(bo[:, 0].mean(), 2), ブレイク72本後=round(bo[:, 1].mean(), 2),
               だまし率=round(np.mean(fb), 2), 走った後24本=round(np.mean(mr), 2), ヒゲ率=round(wick, 2), 急変率=round(spike * 100, 2),
               コスト_ATR=round(cost, 3), H1転換成功=round(np.mean(ok), 2), H4転換_年=round(len(four) / yrs, 1))
    print(out, flush=True); return out

if __name__ == '__main__':
    rows = [main(s) for s in sys.argv[1:]]
    pd.DataFrame(rows).to_pickle(f'gbp_{sys.argv[1]}.pkl')
