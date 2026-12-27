"""クロック and the technical EAs on the same account at the same time (no MT5):  python -m mt5_ea.clock.tests.test_together"""
import json, multiprocessing as mp, os, pathlib, tempfile, time
from types import SimpleNamespace as NS

import pandas as pd

from mt5_ea.clock import clock as M
from mt5_ea.live import runner as L, reservations as RV
from mt5_ea.live.alerts import _single_instance
from mt5_ea.live.broker import PaperBroker


def reader(f, q):
    c = M.Settings(f); bad = 0; t = time.time()
    while time.time() - t < 3:
        c.tried = -1e9; x = c(); bad += not (x.get('running') is True and len(x.get('pad', '')) == 200000)
    q.put(bad)


def main():
    d = pathlib.Path(tempfile.mkdtemp()); tech = set(L.MAGIC.values()) | {RV.RES_MAGIC}; assert not tech & set(M.MAGIC.values())
    # each side sees and closes only its own positions
    b = PaperBroker(); b.now = pd.Timestamp('2026-12-15 05:00'); t0 = pd.date_range('2026-12-10', periods=600, freq='15min'); b.set_bars('USDJPY', pd.DataFrame(dict(t=t0, o=150., h=150., l=150., c=150.))); b.quote = lambda s: (150., 150.01); own = L.MAGIC['P@USDJPY'] if 'P@USDJPY' in L.MAGIC else min(L.MAGIC.values())
    b.open('USDJPY', 1, .1, 149, None, own, 'tech'); b.open('USDJPY', 1, .3, 148.5, None, M.MAGIC['A', 'USDJPY'], 'CLA@USDJPY x12150200')
    R = L.Runner(b, state_file=d / 's.json', config_file=d / 'c.json', account_kind='live'); assert [p.comment for p in R._live_positions(L.KEY_OF[own])] == ['tech']
    R.state['tickets'] = {}; R.sweep_closed(); assert len(b._pos) == 2
    h = M.Clock(b, lambda: {}, d / 'k.json'); assert [p.comment[:3] for p in b.positions(set(M.KEY_OF))] == ['CLA']
    h.exits(pd.Timestamp('2026-12-15 02:00', tz='UTC') + pd.Timedelta(hours=1)); assert [p.comment for p in b._pos] == ['tech']               # its time is over: only the clock position closes
    # Telegram stop reaches the clock through the file, also when Windows refuses the rename for a moment
    R.set_config(dict(running=True, clock=dict(eas=dict(A=dict(mode='auto', lev=5, syms=dict(USDJPY=True)))))); c = M.Settings(d / 'c.json'); h.config = c
    assert h.running() and h.ea_cfg('A', 'USDJPY') == ('auto', 5.0); real = pathlib.Path.replace; n = [0]

    def busy(self, p):
        n[0] += 1
        if n[0] % 6: raise PermissionError('in use')
        return real(self, p)
    pathlib.Path.replace = busy
    try: R.emergency_stop(); h.save()
    finally: pathlib.Path.replace = real
    c.tried = -1e9; assert not h.running() and R.state['tg_stop']; R.set_config(dict(running=True)); c.tried = -1e9; assert not h.running()     # an old setting from the app does not start it again
    (d / 'c.json').write_text('{'); c.tried = -1e9; c.x = dict(running=True); assert c()['running']; c.good -= 11; assert c() == {}             # half-written file: 10 s of the last one, then all off
    # one process writes, one reads all the time
    f = d / 'x.json'; big = dict(running=True, pad='x' * 200000); L.save_json(f, big); q = mp.Queue(); p = mp.Process(target=reader, args=(f, q)); p.start(); t = time.time(); w = 0
    while time.time() - t < 2.5: L.save_json(f, big); w += 1
    assert q.get(timeout=10) == 0; p.join()
    a = _single_instance(d / 'k.lock'); assert a and _single_instance(d / 'k.lock') is None                                                    # never two clocks on one account
    # the live account without clock settings: nothing on
    h.config = lambda: dict(running=True); assert all(h.ea_cfg(e, s)[0] == 'off' for e, s in M.KEYS)
    print(f'together ok (writes while reading: {w})')


if __name__ == '__main__':
    main()
