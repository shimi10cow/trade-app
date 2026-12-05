"""C-family variants on cross yen (and DL on USDCHF) over three periods."""
import sys, traceback
import numpy as np, pandas as pd
import gen, run_p, run_old, run_anc
from gen import Frames, C_, CA, TL, h4_legs, feats
from mt5_ea.live import engine as E
from mt5_ea.live.env import Env
OUT = gen.OUT.parent / 'gen2'; OUT.mkdir(exist_ok=True)
CAEX = dict(win=4, exit='m15', act=1.5, h4sw=0.0)

def cvar(F, legs=None, over=None, strength=False, h1dev=2.0, notri=True):
    env = Env(F.m15_all); ev = C_.events(F)
    if legs:
        lg = h4_legs(F); ev = [e for e in ev if legs[0] <= lg(e['t'], e['side']) <= legs[1]]
    cfg = dict(C_.CFG, **(over or {}))
    if not notri: cfg.pop('notri', None)
    dv = C_.h1dev_ok(F, h1dev)
    r = E.run(F, ev, cfg, env_ok=lambda cf, t, s: env.ok(cf, t, s) and dv(t, s))
    tr = r['trades']
    if strength and len(tr): tr = tr[[C_.strong(t) for t in tr.tag]].reset_index(drop=True)
    return dict(trades=tr)

V = {
    'C': lambda F: cvar(F), 'C_str': lambda F: cvar(F, strength=True),
    'C_L14': lambda F: cvar(F, legs=(1, 4)), 'C_L14_str': lambda F: cvar(F, legs=(1, 4), strength=True),
    'C_caex': lambda F: cvar(F, over=CAEX), 'CA': lambda F: CA.run(F), 'CA_cex': lambda F: cvar(F, legs=(1, 4), over=dict(h1dev=None)) ,
    'C_nodev': lambda F: cvar(F, h1dev=None), 'C_dside': lambda F: cvar(F, over=dict(dside=4)),
    'DL_z1': lambda F: TL.run_daily(F, zone=1.0), 'DL': lambda F: TL.run_daily(F),
}

def main(sym, names, tag):
    mod = {'p': run_p, 'old': run_old, 'anc': run_anc}[tag]
    m = mod.load(sym); F = Frames(m, mod.START); cost = run_p.PIPS[sym] * 1e-4; F.COST = cost
    for nm in names:
        try:
            tr = V[nm](F)['trades']
            if not isinstance(tr, pd.DataFrame) or not len(tr): print(tag, sym, nm, 0, flush=True); continue
            tr = tr.copy(); tc = [c for c in ('t', 'time', 'entry_t') if c in tr][0]; tr['t'] = pd.to_datetime(tr[tc])
            tr = tr[tr.t >= mod.START].reset_index(drop=True)
            tr['R'] = tr.side * (tr.exit - tr.entry) / tr.risk - cost / tr.risk
            f = pd.concat([tr[['t', 'side', 'entry', 'risk', 'exit', 'exit_t', 'R']].reset_index(drop=True), feats(F, m, tr, sym)], axis=1)
            f['sym'] = sym; f['ea'] = nm; f['per'] = tag; f.to_pickle(OUT / f'{tag}_{nm}_{sym}.pkl')
            print(tag, sym, nm, len(f), f'{f.R.mean():+.2f}', flush=True)
        except Exception as e:
            print(tag, sym, nm, 'ERR', repr(e)[:200], flush=True); traceback.print_exc()

if __name__ == '__main__':
    tag = sys.argv[1]; names = sys.argv[2].split(',')
    for s in sys.argv[3:]: main(s, names, tag)
