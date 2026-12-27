"""クロック tests.  python -m mt5_ea.clock.tests.test_clock [holidays|mt5|ahead|sim FROM TO]
CLOCK_BARS = folder with {SYMBOL}.parquet (UTC index, open / high / low / close), as research/studies/trade_no_ie/keep/prices."""
import datetime as dt
import os
import random
import sys
import tempfile
from pathlib import Path

import pandas as pd

from mt5_ea.clock import holidays_jpus as H, rules as R
from mt5_ea.clock.clock import Clock, LEV
from mt5_ea.live.broker import PaperBroker
from mt5_ea.live.sizing import SymbolSpec

BARS = Path(os.environ.get('CLOCK_BARS', 'prices'))


def m15(sym, a, b):
    d = pd.read_parquet(BARS / f'{sym}.parquet', columns=['open', 'high', 'low', 'close']); d = d[(d.index >= a) & (d.index < b)]
    return d.resample('15min').agg(dict(open='first', high='max', low='min', close='last')).dropna()


def test_holidays():
    import holidays
    for y in range(2010, 2041):
        assert set(holidays.JP(years=y)) == set(H.japan(y)), y
        n = {d for d in holidays.NYSE(years=y)} - {dt.date(2012, 10, 29), dt.date(2012, 10, 30), dt.date(2018, 12, 5), dt.date(2025, 1, 9)}
        assert n == set(H.us(y)) | {H.good_friday(y)}, y
    off = {d: n for y in range(2020, 2028) for d, n in H.japan(y).items()}; x = dict(off); x[dt.date(2027, 6, 1)] = '新しい祝日'; del x[dt.date(2027, 8, 11)]
    assert H.differences(x) == ([dt.date(2027, 6, 1)], [dt.date(2027, 8, 11)])
    c = H.Calendar(2026, 2027, x, {'del_us': ['2027-07-05']}); assert dt.date(2027, 6, 1) in c.bank and dt.date(2027, 8, 11) not in c.bank and dt.date(2027, 7, 5) not in c.us_
    print('holidays ok')


def test_ahead(n=60):
    """The same day computed from bars cut at its own start (230 days back) and from the full bars must give the same orders."""
    a, b = pd.Timestamp('2023-01-01', tz='UTC'), pd.Timestamp('2026-12-20', tz='UTC'); B = {s: m15(s, a, b) for s in R.SYMBOLS}; full = R.Tables(B); cal = H.Calendar(2023, 2026)
    days = [d.date() for d in pd.bdate_range('2023-12-01', '2026-12-18') if cal.fx(d.date())]; random.seed(3); k = 0
    for d in random.sample(days, n):
        t = R.at(d, 'NY', -420); T = R.Tables({s: x[(x.index < t) & (x.index >= t - pd.Timedelta(days=230))] for s, x in B.items()})
        p, q = R.orders(d, cal, R.signals(d, cal, T)), R.orders(d, cal, R.signals(d, cal, full)); assert p == q, d; k += len(p)
    print(f'no look-ahead ok: {n} days, {k} orders')


class Sim(PaperBroker):
    """Quotes = the open of the running M15 bar; server time as XM."""
    def load(self, B):
        self.B = B; self.E = {s: x.index for s, x in B.items()}
        jpy = {'JPY': 100000 * .001, 'USD': 1.0 * 150, 'CHF': 170.0, 'GBP': 200.0, 'AUD': 100.0}
        self.specs = {s: SymbolSpec(.01, .01, 50, .001 if s.endswith('JPY') else .00001, jpy[s[-3:]]) for s in R.FX9}; self.specs['US100'] = SymbolSpec(.1, .1, 50, .01, .01 * 150)

    def bars(self, sym, days):
        x = self.B[sym]; i = self.E[sym].searchsorted(self.utc - pd.Timedelta(minutes=15), side='right'); j = self.E[sym].searchsorted(self.utc - pd.Timedelta(days=days)); x = x.iloc[j:i]
        return pd.DataFrame(dict(t=x.index.tz_convert('Europe/Athens').tz_localize(None), o=x.open.values, h=x.high.values, l=x.low.values, c=x.close.values))

    def spec(self, s):              # tick value from the quotes of the moment
        p, q = self.specs[s], 'USD' if s == 'US100' else s[3:]; uj = self.last_close('USDJPY')
        fx = 1.0 if q == 'JPY' else uj if q == 'USD' else uj / self.last_close('USDCHF') if q == 'CHF' else uj * self.last_close(q + 'USD')
        return SymbolSpec(p.volume_min, p.volume_step, p.volume_max, p.tick_size, p.tick_size * (1 if s == 'US100' else 100000) * fx)

    def _i(self, s): return self.E[s].searchsorted(self.utc, side='right') - 1
    def last_close(self, s): return float(self.B[s].open.iloc[self._i(s)])
    def quote(self, s): p = self.last_close(s); return p, p

    def server_now(self, s='EURUSD'):
        t = self.E[s][self._i(s)]; t = self.utc if self.utc - t < pd.Timedelta(minutes=15) else t + pd.Timedelta(minutes=15)
        return t.tz_convert('Europe/Athens').tz_localize(None)

    def open(self, *a, **k): k.pop('max_loss', None); k.pop('equity_cap', None); return super().open(*a, **k)


def test_sim(fr, to, step=5):
    a, b = pd.Timestamp(fr, tz='UTC'), pd.Timestamp(to, tz='UTC'); B = {s: m15(s, a - pd.Timedelta(days=235), b + pd.Timedelta(days=3)) for s in R.SYMBOLS}
    br = Sim(balance=1e7); br.load(B); rec = []; notes = []; f = tempfile.mkdtemp() + '/s.json'; cfg = dict(running=True, clock=dict(eas={k: dict(mode='auto', lev=v, syms={s: True for s in R.EAS[k]}) for k, v in LEV.items()}))
    note = lambda k, t: notes.append((k, t)); mk = lambda: Clock(br, lambda: cfg, f, 'demo', note, lambda x, p: rec.append((x, p)))
    h = mk(); t = a; opened = []; n0 = 1000; lost = 0; seen = {}
    while t < b:
        br.utc = t; br.now = t.tz_convert('Europe/Athens').tz_localize(None)
        if t.minute % 15 == 0:
            for s in R.SYMBOLS:
                i = br._i(s) - 1
                if br.E[s][i] == t - pd.Timedelta(minutes=15): x = B[s].iloc[i]; br.on_bar(s, pd.Series(dict(h=x.high, l=x.low)))
        h.step(t)
        for p in br._pos: seen.setdefault(p.ticket, (p, t))
        if t.hour == 13 and t.minute == 0 and t.day % 5 == 0:         # restart; every other time the state file is lost as well
            lost += 1; h.save()
            if lost % 2: os.remove(f)
            h = mk()
        t += pd.Timedelta(minutes=step)
    full = R.Tables(B); cal = H.Calendar(a.year - 1, b.year); want = {}
    for d in pd.bdate_range(a.date(), b.date()):
        d = d.date()
        if not cal.fx(d): continue
        os_ = R.orders(d, cal, R.signals(d, cal, full))
        if d.weekday() in (1, 2, 3):
            for s in R.FX9:
                en = br.E[s] + pd.Timedelta(minutes=15); pr = lambda q, en=en, s=s: float(B[s].close.iloc[en.searchsorted(q, side='right') - 1])
                o = R.s_check(d, s, R.atr14(full, s, d), pr, b + pd.Timedelta(days=9)); os_ += [o] if o else []
        for o in os_:
            if a <= o.start and o.end < b: want[(f'CL{o.ea}@{o.symbol}', o.start.floor('5min'))] = o
    cl = {c['ticket']: c for c in br.closed}; got = {(p.comment.split(' ')[0], q): (p, cl.get(k)) for k, (p, q) in seen.items() if k in cl}
    miss = [k for k in want if k not in got]; extra = [k for k in got if k not in want]; bad = []; sl = 0; two = pd.Timedelta(minutes=step)
    for k in want:
        if k not in got: continue
        p, c = got[k]; o = want[k]; et = pd.Timestamp(c['close_t']).tz_localize('Europe/Athens').tz_convert('UTC')
        if c['why'] == 'sl': sl += 1
        elif p.side != o.side or not (pd.Timedelta(0) <= et - o.end <= two): bad.append((k, str(o.end), str(et), c['why']))
    print(f'sim {fr}..{to}: wanted {len(want)}, traded {len(got)}, missing {len(miss)}, extra {len(extra)}, wrong side / late exit {len(bad)}, stops {sl}, restarts {lost}, still open {len(br._pos)}')
    print(' missing', [(k[0], str(k[1])) for k in miss[:12]]); print(' extra', [(k[0], str(k[1])) for k in extra[:8]]); print(' bad', bad[:8]); er = [x for x in notes if x[0] in ('error', 'signal')]; print(' errors', len(er), er[:4])


def test_mt5():
    """The real MT5Broker (its order_guard included) on a fake terminal: every EA-symbol pair opens at its default multiple and closes on time."""
    from types import SimpleNamespace as NS
    from mt5_ea.clock import clock as M
    from mt5_ea.live.broker import MT5Broker
    from mt5_ea.live.tests.test_order_guard import FakeMT5
    now = pd.Timestamp('2026-12-15 03:00', tz='UTC'); srv = int(now.tz_convert('Europe/Athens').tz_localize(None).timestamp())
    px = dict(USDJPY=161.9, EURUSD=1.07, GBPUSD=1.28, AUDUSD=.652, USDCHF=.862, EURJPY=173.3, GBPJPY=207.2, EURGBP=.836, EURAUD=1.643, US100=21000.)

    class F(FakeMT5):
        POSITION_TYPE_BUY = 0; ORDER_FILLING_FOK = 0

        def __init__(self):
            super().__init__(equity=1_000_000, margin_free=1_000_000); self.pos = []; self.n = 0; self.sym = {}; self.ticks = {}
            for s, p in px.items():
                q = 'USD' if s == 'US100' else s[3:]; nm = 'US100Cash#' if s == 'US100' else s + '#'; j = q == 'JPY'
                self.sym[nm] = NS(currency_profit=q, trade_contract_size=1 if s == 'US100' else 100000, trade_tick_size=.01 if s == 'US100' else .001 if j else .00001, trade_tick_value=1.,
                                  volume_min=.1 if s == 'US100' else .01, volume_step=.1 if s == 'US100' else .01, volume_max=50, bid=p, filling_mode=1, digits=5)
                self.ticks[nm] = NS(bid=p, ask=p, time=srv)
            for c, v in (('CHF', 187.8), ('GBP', 207.2), ('AUD', 105.5)): self.ticks[c + 'JPY#'] = NS(bid=v, ask=v, time=srv)

        def symbol_select(self, *a): return True
        def symbols_get(self): return []
        def fx(self, n): q = self.sym[n].currency_profit; return 1. if q == 'JPY' else dict(USD=161.9, CHF=187.8, GBP=207.2, AUD=105.5)[q]
        def order_calc_profit(self, t, n, vol, a, b): return (b - a) * (1 if t == 0 else -1) * vol * self.sym[n].trade_contract_size * self.fx(n)
        def order_calc_margin(self, *a): return 1000.
        def order_check(self, r): return NS(retcode=0)
        def positions_get(self): return list(self.pos)

        def order_send(self, r):
            if 'position' in r: self.pos = [p for p in self.pos if p.ticket != r['position']]
            else:
                self.n += 1; self.pos.append(NS(ticket=self.n, symbol=r['symbol'], type=r['type'], volume=r['volume'], price_open=r['price'], sl=r['sl'], tp=0, magic=r['magic'], comment=r['comment'], time=srv))
            return NS(retcode=10009, order=self.n, price=r['price'], volume=r['volume'])
    m = F(); b = MT5Broker.__new__(MT5Broker); b.mt5 = m; b.deviation = 20; b._names = {}; b.path = ''
    cfg = dict(running=True, clock=dict(eas={k: dict(mode='auto', lev=v, syms={s: True for s in R.EAS[k]}) for k, v in LEV.items()})); notes = []; f = tempfile.mkdtemp() + '/s.json'
    h = Clock(b, lambda: cfg, f, 'demo', lambda k, t: notes.append((k, t)), None)
    end = now + pd.Timedelta(hours=2); mk = lambda ea, s, side=1, st=now: R.Order(ea, s, side, st, end, now.date())
    cap, M.TOTAL_MAX = M.TOTAL_MAX, 1e9                                                                      # all 43 at once never happens: cap tested below
    for ea, s in M.KEYS: h.try_enter(mk(ea, s), now); h.try_enter(mk(ea, s), now)                       # twice: only one order
    er = [x for x in notes if x[0] in ('error', 'signal')]; assert not er, er; assert len(m.pos) == len(M.KEYS) == len({p.magic for p in m.pos}); assert all(len(p.comment) <= 31 and p.sl > 0 for p in m.pos)
    for p in m.pos:
        ea, s = M.KEY_OF[p.magic]; want = LEV[ea] * M.FACTOR.get((ea, s), 1); base = p.price_open * m.sym[p.symbol].trade_contract_size * m.fx(p.symbol) * p.volume / 1e6
        assert want * .75 <= base <= want + 1e-9, (ea, s, want, base)
    M.TOTAL_MAX = cap; k = m.n; h.state['done'] = {}; h._sent = {}; keep = m.pos; m.pos = [p for p in keep if p.magic != M.MAGIC['A', 'USDJPY']]; h.try_enter(mk('A', 'USDJPY'), now)
    assert m.n == k and '上限' in notes[-1][1]; m.pos = keep                                                 # the total of all clock positions is capped
    h.exits(end - pd.Timedelta(seconds=1)); assert len(m.pos) == len(M.KEYS)
    cfg['running'] = False; os.remove(f); h = Clock(b, lambda: cfg, f, 'demo', lambda k, t: notes.append((k, t)), None)
    h.exits(end); assert not m.pos                                       # stopped and the state file lost: still closed on time
    n = m.n; h.try_enter(mk('A', 'USDJPY'), now); assert m.n == n                                       # stopped: no entry
    cfg['running'] = True; h.try_enter(mk('A', 'USDJPY', 1, now - pd.Timedelta(minutes=4)), now); assert m.n == n   # too late
    cfg['clock']['eas']['G6']['lev'] = 10; h.try_enter(mk('G6', 'AUDUSD'), now); assert m.n == n and '16%' in notes[-1][1], notes[-1]   # 23 % at the stop
    e = cfg['clock']['eas']['A2']; e['syms']['USDJPY'] = False; h.try_enter(mk('A2', 'USDJPY'), now); assert m.n == n                      # symbol off
    e['syms']['USDJPY'] = True; e['mode'] = 'signal'; h.try_enter(mk('A2', 'USDJPY'), now); assert m.n == n and notes[-1][0] == 'signal'     # signal only
    h.state['peak'] = 1_200_000; h.try_enter(mk('G1', 'USDJPY'), now); full = m.pos[-1].volume                                               # DD 17 %: full size unless dd_half
    cfg['clock']['dd_half'] = True; h.try_enter(mk('G2', 'USDJPY'), now); assert abs(m.pos[-1].volume - full / 2) <= .011; n = m.n
    h.config = lambda: dict(running=True); h.try_enter(mk('G3', 'USDJPY'), now); assert m.n == n; h.config = lambda: cfg                    # no clock settings: nothing
    for t in m.ticks.values(): t.time = srv - 3600
    h.try_enter(mk('B', 'USDJPY'), now); assert m.n == n                                                 # market closed
    for t in m.ticks.values(): t.time = srv
    c0 = cfg['clock']['eas']; c0['A2']['mode'] = 'auto'; h.state['peak'] = 0; n = m.n                                                      # lateness: 1 min, S 2 min, NASDAQ 5 min, never silent
    late = lambda ea, s, sec: (h.try_enter(mk(ea, s, 1, now - pd.Timedelta(seconds=sec)), now), m.n)[1]; m.pos = []
    assert late('E', 'USDCHF', 61) == n and '61 秒遅れ' in notes[-1][1]; assert late('O', 'EURUSD', 59) == n + 1 and '予定から 59 秒' in notes[-1][1], notes[-1]
    assert late('S', 'EURUSD', 121) == n + 1 and late('S', 'GBPUSD', 119) == n + 2; assert late('H', 'US100', 301) == n + 2; k = len(notes)
    from pathlib import Path
    row = Path(h.state_file).with_name('entry_times.csv').read_text(encoding='utf-8-sig').splitlines(); assert any('CLO@EURUSD' in x and ',59,' in x for x in row) and any('見送り（遅れ）' in x for x in row); print(row[0]); print(row[-3])
    c0['L']['mode'] = 'off'; late('L', 'GBPJPY', 90); assert len(notes) == k                                                                 # switched off: no message
    print(f'MT5 order path ok: {len(M.KEYS)} EA-symbol pairs')


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else ''
    if w in ('', 'holidays'): test_holidays()
    if w in ('', 'mt5'): test_mt5()
    if w in ('', 'ahead'): test_ahead()
    if w in ('', 'sim'): test_sim(*(sys.argv[2:4] if len(sys.argv) > 3 else ('2026-09-01', '2026-12-18')))
