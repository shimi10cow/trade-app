"""A refinement, 5 years (user 2026-12-17): A@EURUSD variants (N1 + P's ext gate), and the base on other symbols."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import ts7
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.eas import a as A_
from mt5_ea.live.eas.pgate import gate as pgate
OUT = Path(__file__).parent / 'rq'; OUT.mkdir(exist_ok=True)
N1 = A_.N1
def a(ext=True, **kw):
    cfg = dict(N1, **kw)
    fn = lambda F, env: A_.run(F, env=env, cfg=cfg)
    return pgate(fn, 'ext') if ext else fn
V = {
 'base': a(), 'noExt': a(ext=False),
 'win48': a(win=48), 'win120': a(win=120), 'tol02': a(tol=0.2), 'tol05': a(tol=0.5),
 'major': a(kinds=('major',)), 'prov': a(kinds=('prov',)), 'w': a(kinds=('w',)), 'H4H1': a(tfs=('H4', 'H1')),
 'buf05': a(buf=0.5), 'buf15': a(buf=1.5), 'act05': a(h1act=0.5), 'act15': a(h1act=1.5), 'act2': a(h1act=2.0),
 'noMA': a(ma=False), 'noD': a(dside=None), 'noDev': a(maxdev=None),
}
def main(syms, only=None, tag='p'):
    for sym in syms:
        mod = ts7.LOADERS[tag]; m = mod.load(sym); F = Frames(m, mod.START); env = Env(F.m15_all)
        cost = ts7.PIPS[sym] * 1e-4; rows = []
        for v, fn in V.items():
            if only and v not in only: continue
            try: tr = pd.DataFrame(fn(F, env)['trades'])
            except Exception as ex: print(sym, v, 'ERR', ex, flush=True); continue
            if not len(tr): print(sym, v, 0, flush=True); continue
            tr = tr[pd.to_datetime(tr.t) >= mod.START]
            R = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
            rows.append(pd.DataFrame(dict(sym=sym, v=v, t=pd.to_datetime(tr.t).values, side=tr.side.values, R=R.values)))
            print(sym, v, len(tr), f'{R.mean():+.3f}', flush=True)
        if rows: pd.concat(rows).to_pickle(OUT / f'A_{sym}_{tag}.pkl')
if __name__ == '__main__':
    if sys.argv[1] == 'all': main(['EURUSD'])
    else: main(sys.argv[1:], only=['base', 'noExt'])
