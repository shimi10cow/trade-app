"""The app's holiday list = the EA's (needs node):  python -m mt5_ea.clock.tests.test_holidays_app"""
import json
import pathlib
import subprocess
import tempfile

import pandas as pd

from mt5_ea.clock import clock as M, holidays_jpus as H
from mt5_ea.live import runner as L
from mt5_ea.live.broker import PaperBroker


def main():
    s = (pathlib.Path(__file__).resolve().parents[3] / 'ea_live.js').read_text(encoding='utf-8'); i = s.index('  const HOL = '); j = s.index('  window.eaHolRules', i)
    js = s[i:j] + "const o={};for(let y=2020;y<=2040;y++)o[y]=[HOL.jp(y),HOL.us(y),HOL.gf(y)];console.log(JSON.stringify(o))"
    o = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, encoding='utf-8', check=True).stdout)
    for y, (jp, us, gf) in o.items():
        y = int(y); assert jp == {str(d): n for d, n in H.japan(y).items()}, y; assert set(us) == {str(d) for d in H.us(y)}, y; assert gf == str(H.good_friday(y)), y
    # Cabinet Office check -> file -> heartbeat text -> what the app reads
    d = pathlib.Path(tempfile.mkdtemp()); h = M.Clock(PaperBroker(), lambda: {}, d / 'k.json', 'live'); now = pd.Timestamp('2026-12-28', tz='UTC')
    R = L.Runner(PaperBroker(), state_file=d / 's.json', config_file=d / 'c.json', account_kind='live'); assert R._clock_holidays() == ''
    off = {k: v for y in range(2015, 2028) for k, v in H.japan(y).items()}; h.check_holidays(now, lambda: dict(off)); assert R._clock_holidays() == ',jphol:2026-12-28'
    a, b = H.D(2027, 6, 1), H.D(2027, 8, 11); off[a] = 'x'; del off[b]; h.check_holidays(now + pd.Timedelta(days=8), lambda: off); assert R._clock_holidays() == ',jphol:2027-01-05:+2027-06-01:-2027-08-11'
    c = h.cal(now); assert a in c.bank and b not in c.bank
    print('app holidays ok')


if __name__ == '__main__':
    main()
