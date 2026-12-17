"""T / R engine per symbol, 5 years (user 2026-12-17): T1t gate variants and R2c variants on every symbol."""
import sys, bisect
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import ts7
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.eas import rt as RT, h4lines as H4L
from mt5_ea.live.eas.wave import axis_filter
from mt5_ea.live.eas.h4gate import gate
from mt5_ea.live.eas.pgate import gate as pgate
from research.core import engine_m15 as EM
M15 = pd.Timedelta(minutes=15)
OUT = Path(__file__).parent / 'tq'; OUT.mkdir(exist_ok=True)

def mkcfg(F, env, kind, er=0.10, d=True, h1=True, tri=True, sideh=False, rs=0.7):
    R1bars = [b[0] for b in F.R1['bars']]; C1 = F.C1
    def h1_ok(t, s):
        k = bisect.bisect_right(C1, t + M15) - 1
        return k >= 0 and R1bars[k] == ('up' if s == 1 else 'down')
    def feat(t, s):
        k = bisect.bisect_right(env.C4, t) - 1
        return env.ER[k], s * (env.cv[k] - env.S200[k]) / env.A[k], s * (env.cv[k] - env.S1200[k]) / env.A[k]
    if kind == 'R':
        return EM.Config(extra_filter=lambda t, s: env.ok(dict(env='R2', rs_hi=rs), t + M15, s))
    def f(t, s):
        if h1 and not h1_ok(t, s): return False
        e, sh, sd = feat(t, s)
        if d and not sd > 0: return False
        if er is not None and not e > er: return False
        if sideh and not sh > 0: return False
        if tri and not env.ok(dict(notri='H4'), t + M15, s): return False
        return True
    return EM.Config(use_long_ma=False, extra_filter=f)

CUR = {}
_g = RT.gates
RT.gates = lambda F, env: dict(_g(F, env), X=lambda: mkcfg(F, env, **CUR))

def eng(F, env, trail=2.0, sl_fn=None, **kw):
    CUR.clear(); CUR.update(kw)
    return RT.run(F, 'X', env=env, seed=False, trail_R=trail, sl_fn=sl_fn)

V = {
 'T': lambda F, e: eng(F, e, kind='T'),
 'T15': lambda F, e: eng(F, e, 1.5, kind='T'),
 'noER': lambda F, e: eng(F, e, kind='T', er=None),
 'ER15': lambda F, e: eng(F, e, kind='T', er=0.15),
 'noD': lambda F, e: eng(F, e, kind='T', d=False),
 'noH1': lambda F, e: eng(F, e, kind='T', h1=False),
 'sideH': lambda F, e: eng(F, e, kind='T', sideh=True),
 'noTri': lambda F, e: eng(F, e, kind='T', tri=False),
 'T2': lambda F, e: axis_filter(F, eng(F, e, 1.5, sl_fn=H4L.near_skip(F), kind='T')),
 'Topen': lambda F, e: gate(lambda F, env: eng(F, env, kind='T'), 'open')(F, e),
 'Tband': lambda F, e: pgate(lambda F, env: eng(F, env, kind='T'), 'band')(F, e),
 'R': lambda F, e: eng(F, e, kind='R'),
 'Rslope': lambda F, e: gate(lambda F, env: eng(F, env, kind='R'), 'slope')(F, e),
 'R6': lambda F, e: eng(F, e, kind='R', rs=0.6),
 'R6slope': lambda F, e: gate(lambda F, env: eng(F, env, kind='R', rs=0.6), 'slope')(F, e),
 'R8': lambda F, e: eng(F, e, kind='R', rs=0.8),
}

import os
ONLY = os.environ.get('V', '').split(',') if os.environ.get('V') else None
def main(sym, tag='p'):
    mod = ts7.LOADERS[tag]; m = mod.load(sym); F = Frames(m, mod.START); env = Env(F.m15_all)
    cost = ts7.PIPS[sym] * 1e-4; rows = []
    for v, fn in V.items():
        if ONLY and v not in ONLY: continue
        try:
            tr = pd.DataFrame(fn(F, env)['trades'])
        except Exception as ex:
            print(sym, v, 'ERR', ex, flush=True); continue
        if not len(tr): print(sym, v, 0, flush=True); continue
        tr = tr[pd.to_datetime(tr.t) >= mod.START]
        R = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
        rows.append(pd.DataFrame(dict(sym=sym, v=v, t=pd.to_datetime(tr.t).values, side=tr.side.values, R=R.values)))
        print(sym, v, len(tr), f'{R.mean():+.3f}', flush=True)
    if rows: pd.concat(rows).to_pickle(OUT / f'{sym}_{tag}.pkl')

if __name__ == '__main__':
    tag = sys.argv[1]
    for s in sys.argv[2:]: main(s, tag)
