"""Live EAs over 20 years on broker-time data (brk.py), three periods (user 2026-12-18)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import brk; brk.install()
import pandas as pd, ts7
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
OUT = Path(__file__).parent / 'b_ea20'; OUT.mkdir(exist_ok=True)
def main(key, tag):
    sym = key.split('@')[1]; mod = ts7.LOADERS[tag]; m = mod.load(sym)
    if not len(m): print(key, tag, 'no data', flush=True); return
    F = Frames(m, mod.START); tr = pd.DataFrame(BY_KEY[key].run(F, Env(F.m15_all))['trades'])
    if not len(tr): print(key, tag, 0, flush=True); return
    tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]
    tr = tr[pd.to_datetime(tr[tc]) >= mod.START]
    R = tr.side * (tr.exit - tr.entry) / tr.risk - ts7.PIPS[sym] * 1e-4 / tr.risk
    pd.DataFrame(dict(key=key, tag=tag, h='-', t=pd.to_datetime(tr[tc]).values, side=tr.side.values, R=R.values)).to_pickle(OUT / f'{key.replace("@","_")}_{tag}.pkl')
    print(key, tag, len(tr), f'{R.mean():+.3f}', flush=True)
if __name__ == '__main__':
    for k in sys.argv[2:]:
        for t in sys.argv[1].split(','): main(k, t)
