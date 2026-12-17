"""R refinement, 5 years EURUSD (user 2026-12-17): entry / environment / exit variants of R@EURUSD (R2c + H4 slope gate)."""
import sys, bisect
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import ts7
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.eas import rt as RT
from mt5_ea.live.eas.h4gate import gate
from research.core import engine_m15 as EM
M15 = pd.Timedelta(minutes=15)
OUT = Path(__file__).parent / 'rq'; OUT.mkdir(exist_ok=True)
CUR = {}

def mkcfg(F, env, rs=0.7, sh=3, er=None, sd=None, tp=None, half=False, trail=2.0, rng=60):
    def f(t, s):
        x = env.ctx_at(t + M15, s)
        if not (x['rs'] > rs and x['sh'] < sh): return False
        if er is not None and not x['er'] < er: return False
        if sd is not None and not sd(x['sd']): return False
        return True
    cfg = EM.Config(extra_filter=f, trail_start_R=trail, tp_half=half)
    if tp == 'range':
        H, L, C4 = F.h4.h.to_numpy(), F.h4.l.to_numpy(), F.C4
        def tpf(t, s, e, r):
            k = bisect.bisect_right(C4, pd.Timestamp(t) + M15)
            if k < rng: return None
            lv = H[k - rng:k].max() if s == 1 else L[k - rng:k].min()
            return lv if s * (lv - e) > 0.5 * r else None
        cfg.tp_fn = tpf
    elif tp is not None:
        cfg.tp_fn = lambda t, s, e, r, m=tp: e + s * m * r
    return cfg

_g = RT.gates
RT.gates = lambda F, env: dict(_g(F, env), X=lambda: mkcfg(F, env, **CUR))
def eng(**kw):
    def run(F, env):
        CUR.clear(); CUR.update(kw)
        return RT.run(F, 'X', env=env, seed=False)
    return run
def sl(**kw): return gate(eng(**kw), 'slope')

V = {
 'base': sl(), 'noSlope': eng(), 'rs6': sl(rs=0.6), 'rs8': sl(rs=0.8),
 'sh2': sl(sh=2), 'sh1': sl(sh=1), 'er08': sl(er=0.08), 'er05': sl(er=0.05),
 'dWith': sl(sd=lambda v: v > 0), 'dAgainst': sl(sd=lambda v: v < 0),
 'tp2': sl(tp=2), 'tp3': sl(tp=3), 'tp2half': sl(tp=2, half=True), 'tpRange': sl(tp='range'), 'tpRange30': sl(tp='range', rng=30),
 'tpRangeHalf': sl(tp='range', half=True),
 'tr1': sl(trail=1.0), 'tr15': sl(trail=1.5), 'tr3': sl(trail=3.0), 'trNone': sl(trail=99),
}

def main(sym='EURUSD', tag='p'):
    mod = ts7.LOADERS[tag]; m = mod.load(sym); F = Frames(m, mod.START); env = Env(F.m15_all)
    cost = ts7.PIPS[sym] * 1e-4; rows = []
    for v, fn in V.items():
        tr = pd.DataFrame(fn(F, env)['trades'])
        if not len(tr): print(v, 0, flush=True); continue
        tr = tr[pd.to_datetime(tr.t) >= mod.START]
        R = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
        if 'R' in tr and tr.get('tp_half') is not None: pass
        rows.append(pd.DataFrame(dict(sym=sym, v=v, t=pd.to_datetime(tr.t).values, side=tr.side.values, R=R.values, Reng=tr.R.values)))
        print(v, len(tr), f'{R.mean():+.3f} eng {tr.R.mean():+.3f}', flush=True)
    pd.concat(rows).to_pickle(OUT / f'R_{sym}_{tag}.pkl')

if __name__ == '__main__':
    main(*sys.argv[1:])
