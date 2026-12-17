"""Stagnation -> stop to H1 / M15 swings, for the adopted mid-trend EAs (user 2026-12-16). Runs the live EA function
(registry) on each period, then overlays: after N M15 bars, if the best move < X R (X=99: always), the stop goes beyond the
latest confirmed swing of tf (dsc buffer) and follows each new one. Only bars before the EA's own exit bar are used."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path('/home/user/trade-app'); sys.path.insert(0, str(ROOT))
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
from mt5_ea.live.eas import dsc
import run_p, run_p2, run_old, run_anc, zipfile
from mt5_ea.live.core import LOG_SYMBOLS, DIV100_SYMBOLS
R = Path('/home/user/trade-app')
SRC = {'XAUUSD': R/'research/data/XAUUSD2003.M5.zip', 'XAGUSD': R/'XAGUSD2003.M15.zip', 'BTCUSD': R/'research/data/BTCUSD2017M5.zip',
       'US30': R/'research/datasets/raw/new/US302014.M5.zip', 'US500': R/'US500Cash#_M15_MT5.csv', 'JP225': R/'JP225Cash#_M15_MT5.csv'}
PIPS = dict(run_p.PIPS, XAUUSD=2.5, XAGUSD=4.0, US30=1.5, US500=1.5, JP225=2.0, BTCUSD=8.0)
START = '2021-10-20'
def _mk(start, lo, hi, base):
    class _L:
        START = start
        @staticmethod
        def load(sym):
            if sym not in SRC:
                return base.load(sym)
            p = SRC[sym]
            if p.suffix == '.zip':
                z = zipfile.ZipFile(p); d = pd.read_csv(z.open(z.namelist()[0])); d.columns = ['sym', 'd', 'tm', 'o', 'h', 'l', 'c', 'v']
                d['t'] = pd.to_datetime(d.d.astype(str) + d.tm.astype(str).str.zfill(4), format='%Y%m%d%H%M')
            else:
                d = pd.read_csv(p, encoding='utf-8-sig'); d = d.rename(columns={'time': 't', 'open': 'o', 'high': 'h', 'low': 'l', 'close': 'c'}); d['t'] = pd.to_datetime(d.t)
            d = d[(d.t >= lo) & (d.t < hi)]
            m = d.set_index('t')[['o', 'h', 'l', 'c']].resample('15min', label='left', closed='left').agg(dict(o='first', h='max', l='min', c='last')).dropna().reset_index()
            for z in 'ohlc':
                m[z] = np.round(np.log(m[z]), 6) if sym in LOG_SYMBOLS else (m[z] / 100 if sym in DIV100_SYMBOLS else m[z])
            return m
    return _L
LOADERS = {'p': _mk('2021-10-20', '2017-01-01', '2099-01-01', run_p2), 'old': _mk('2016-10-20', '2014-01-01', '2021-10-20', run_old),
           'anc': _mk('2006-10-20', '2004-01-01', '2016-10-20', run_anc)}
_M = LOADERS['p']
OUT = Path(__file__).parent / 'ts8'; OUT.mkdir(exist_ok=True)
HS = [96, 144, 192, 240, 336]          # hours after the entry (4 / 6 / 8 / 10 / 14 days)
TRAIL = {'P': ('H1', 1.0), 'C': ('H1', 1.0), 'CA': ('M15', 1.5), 'J2': ('H1', 1.0), 'S': ('H1', 2.0), 'Q': ('H1', 1.0), 'DS': ('H1', 1.0),
         'IX': ('H1', 2.0), 'DL': ('M15', 1.0), 'HL': ('H1', 1.0), 'L': ('H1', 1.0), 'L2': ('H1', 1.0)}
ACT = {'Q@AUDJPY': 1.5, 'DS@JP225': 1.5, 'DS@US500': 1.5}
TFS = ['H4']
M15 = np.timedelta64(15, 'm')

def main(key, tag):
    sym = key.split('@')[1]; mod = LOADERS[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cx = dsc._Ctx(F)
    tr = pd.DataFrame(BY_KEY[key].run(F, Env(F.m15_all))['trades'])
    tr = tr[pd.to_datetime(tr.t) >= mod.START].reset_index(drop=True)
    if not len(tr): print(key, 'no trades', flush=True); return
    if 'sl0' not in tr.columns: tr['sl0'] = tr['stop0'] if 'stop0' in tr.columns else tr['sl']
    TM, MH, ML, MC = cx.TM, cx.MH, cx.ML, cx.MC; cost = PIPS[sym] * 1e-4
    piv = {}
    for tf in TFS:
        P = cx.raw[tf]
        for kd in ('lo', 'hi'):
            i = np.nonzero(P[1] == kd)[0]; i = i[np.argsort(P[0][i], kind='stable')]; piv[(tf, kd)] = (P[0][i], P[2][i])
    h1 = m.set_index('t').resample('1h').agg(dict(h='max', l='min', c='last')).dropna()
    a1 = (h1.h - h1.l).rolling(14).mean(); run = h1.c - h1.c.shift(24)
    h4 = F.h4; s75 = h4.c.rolling(75).mean().to_numpy(); c4 = h4.c.to_numpy()
    rows = []
    for x in tr.itertuples():
        s = int(x.side); te = np.datetime64(pd.Timestamp(x.t) + pd.Timedelta(minutes=15))
        q0 = int(np.searchsorted(TM, te)); qe = int(np.searchsorted(TM, np.datetime64(pd.Timestamp(x.exit_t))))
        ent = x.entry; risk = s * (ent - x.sl0)
        if not risk > 0: continue
        k = int(np.searchsorted(cx.C4, te, side='right')) - 1; A = cx.a4[k]
        k1 = h1.index.searchsorted(pd.Timestamp(te) - pd.Timedelta(hours=1), side='right') - 1
        R0 = s * (x.exit - ent) / risk - cost / risk
        r = dict(key=key, tag=tag, t=x.t, side=s, R=R0, run24=run.iat[k1] * s / a1.iat[k1], stretch=(c4[k] - s75[k]) * s / A,
                 risk4=risk / A, bars=qe - q0)
        # H4 Dow step (user 2026-12-17): after the entry, when price breaks the latest confirmed H4 swing high (sells: low),
        # the stop goes 0.1 ATR(H4) beyond the latest confirmed H4 swing low (sells: high); only ever tightens
        kd = 'lo' if s > 0 else 'hi'; ko = 'hi' if s > 0 else 'lo'
        avp, prp = piv[('H4', kd)]; avo, pro = piv[('H4', ko)]
        for act, wh in [(0.0, 0), (0.0, 24), (0.0, 48), (0.0, 96), (0.0, 144), (0.0, 240), (1.0, 0)]:
            R2 = R0; best = -9; st = None; lim = TM[q0] + np.timedelta64(wh, 'h')
            for q in range(q0, qe):
                if st is not None and ((ML[q] <= st) if s > 0 else (MH[q] >= st)):
                    R2 = s * (st - ent) / risk - cost / risk; break
                best = max(best, s * ((MH[q] if s > 0 else ML[q]) - ent) / risk)
                if best < act or TM[q] < lim: continue
                now = TM[q]
                jo = int(np.searchsorted(avo, now, side='right')) - 1          # swings confirmed before this bar
                jp = int(np.searchsorted(avp, now, side='right')) - 1
                if jo < 0 or jp < 0: continue
                brk = (MH[q] > pro[jo]) if s > 0 else (ML[q] < pro[jo])
                if brk:
                    cand = prp[jp] - s * dsc.BUF['H4'] * A
                    if s * (cand - x.sl0) > 0 and s * (MC[q] - cand) > 0 and (st is None or s * (cand - st) > 0):
                        st = cand
            r[f'R_h4_{act:g}_{wh}'] = R2
        rows.append(r)
    f = pd.DataFrame(rows); f.to_pickle(OUT / f'{key.replace("@", "_")}_{tag}.pkl')
    print(key, tag, len(f), f'{f.R.mean():+.3f}' if len(f) else '', flush=True)

if __name__ == '__main__':
    tag = sys.argv[1]
    for k in sys.argv[2:]:
        try: main(k, tag)
        except Exception as ex: print(k, tag, 'ERR', repr(ex)[:200], flush=True)
