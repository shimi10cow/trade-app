"""Engine EAs (R / T2 / T): the 240 h 'start the trail anyway' timer varied (user 2026-12-17)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, '/home/user/trade-app')
import ts5, run_old, run_anc
from mt5_ea.live.core import Frames
from mt5_ea.live.env import Env
from mt5_ea.live.registry import BY_KEY
from mt5_ea.live.eas import rt as RT
HS = [None, 96, 144, 192, 240, 336, 480]
orig = RT._run_engine; CUR = {'h': 240}
def patched(src, cfg):
    h = CUR['h']; cfg.use_delayed_zz = h is not None; cfg.delayed_zz_hours = h or 10**6
    return orig(src, cfg)
RT._run_engine = patched
OUT = Path(__file__).parent / 'tz'; OUT.mkdir(exist_ok=True)

def main(key, tag):
    sym = key.split('@')[1]; mod = {'p': ts5._M, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cost = ts5.PIPS[sym] * 1e-4; rows = []
    for h in HS:
        CUR['h'] = h
        tr = pd.DataFrame(BY_KEY[key].run(F, Env(F.m15_all))['trades'])
        tr = tr[pd.to_datetime(tr.t) >= mod.START]
        R = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
        rows.append(pd.DataFrame(dict(key=key, tag=tag, h=str(h), t=pd.to_datetime(tr.t).values, R=R.values,
                                      hold=(pd.to_datetime(tr.exit_t) - pd.to_datetime(tr.t)).dt.total_seconds().values / 3600)))
        print(key, tag, h, len(tr), f'{R.mean():+.3f}', flush=True)
    pd.concat(rows).to_pickle(OUT / f'{key.replace("@", "_")}_{tag}.pkl')

if __name__ == '__main__':
    tag = sys.argv[1]
    for k in sys.argv[2:]: main(k, tag)
