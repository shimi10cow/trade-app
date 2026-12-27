"""The 24 clock rules (トレードの家, reproduced 2026-12; research/studies/trade_no_ie on branch research/trade-no-ie).

plan(day, cal, T) -> the orders of one trade date: list of Order(ea, symbol, side, start, end) with start / end in UTC.
Everything about prices comes from T (Tables) and only from NY days BEFORE `day`, so nothing here can look ahead.
Times are Tokyo / London / New York wall-clock times, so summer time is handled by the time zone itself.
"""
import datetime as dt
from dataclasses import dataclass

import numpy as np
import pandas as pd

TZ = {'JST': 'Asia/Tokyo', 'NY': 'America/New_York', 'LDN': 'Europe/London'}
FX9 = ('USDJPY', 'EURUSD', 'GBPUSD', 'AUDUSD', 'USDCHF', 'EURJPY', 'GBPJPY', 'EURGBP', 'EURAUD')
NQ = 'US100'; SYMBOLS = FX9 + (NQ,)
pip = lambda s: 0.01 if s.endswith('JPY') else 0.0001
# rule: (time zone, start minute, end minute) counted from 00:00 of the trade date
TIMES = dict(A=('JST', -55, 590), A2=('LDN', 540, 1260), A3=('JST', 570, 595), A4=('JST', 570, 595), B=('JST', 595, 900), C=('NY', 60, 420),
             D=('LDN', 600, 960), E=('JST', 1320, 2040), F=('LDN', 900, 960), G1=('JST', 480, 660), G2=('JST', 1080, 1320), G3=('JST', 600, 720),
             G4=('JST', 1110, 1260), G5=('JST', 510, 750), G6=('JST', 480, 780), H=('JST', 480, 1740), J=('NY', 0, 180), K1=('NY', 660, 1380),
             K2=('NY', 60, 420), L=('LDN', 540, 1020), N=('LDN', 900, 960), N2=('LDN', 840, 960), O=('JST', 1020, 1260))
H_NQ = ('NY', -360, 1095)              # NASDAQ of H: the first price after the daily break (18:00 NY of the evening before) .. 18:15 NY
S_HOURS = range(8, 16); S_HOLD = pd.Timedelta(hours=6); S_LAST = 900      # London hours checked, 6 h, never past 15:00 NY
NO_DATA = {'A', 'A2', 'B', 'C', 'E', 'G1', 'G2', 'G3', 'G4', 'G6'}        # rules that only need the calendar
TITLE = dict(A='五十日の仲値', A2='月末水曜', A3='金曜の仲値', A4='年末の仲値', B='仲値の後', C='欧州朝の売り', D='月末フィキシング', E='月末ドルフラン', F='値決め前のドル買い',
             G1='祝日の朝', G2='米祝日明け', G3='最終金曜', G4='月末3日前の夕方', G5='株の翌朝の戻り', G6='米祝日の豪ドル', H='株の大きな動きの戻り', J='ポンドの続き', K1='円の戻り',
             K2='ユーロの戻り', L='月末のポンド円', N='株急落後のドル買い', N2='月末の最後の2時間', O='ユーロの続き', S='3時間の勢い')
EAS = {'A': ('USDJPY',), 'A2': ('USDJPY',), 'A3': ('USDJPY',), 'A4': ('USDJPY',), 'B': ('USDJPY',), 'C': ('EURUSD', 'GBPUSD'), 'D': ('GBPUSD', 'AUDUSD', 'USDCHF'),
       'E': ('USDCHF',), 'F': ('EURUSD', 'GBPUSD', 'AUDUSD'), 'G1': ('USDJPY',), 'G2': ('USDJPY',), 'G3': ('USDJPY',), 'G4': ('USDJPY',), 'G5': ('USDJPY',), 'G6': ('AUDUSD',),
       'H': ('US100', 'USDJPY', 'USDCHF'), 'J': ('GBPUSD',), 'K1': ('EURJPY',), 'K2': ('EURJPY',), 'L': ('GBPJPY',), 'N': ('GBPUSD', 'AUDUSD'),
       'N2': ('GBPUSD', 'AUDUSD', 'USDCHF', 'EURGBP'), 'O': ('EURUSD',), 'S': FX9}


@dataclass(frozen=True)
class Order:
    ea: str
    symbol: str
    side: int
    start: pd.Timestamp
    end: pd.Timestamp
    day: dt.date

    @property
    def id(self): return f'{self.ea}|{self.symbol}|{self.day}'


def at(day, tz, minute):
    """Wall-clock minute of a date -> UTC (a skipped hour moves forward, a doubled hour = the first one)."""
    t = pd.Timestamp(day) + pd.Timedelta(minutes=minute)
    return t.tz_localize(TZ[tz], ambiguous=True, nonexistent='shift_forward').tz_convert('UTC')


class Tables:
    """Daily closes built from intraday bars. bars: {symbol: DataFrame with a UTC index (bar open) and high / low / close}, `step` minutes long.
    ny16 = last price at 16:00 NY of every weekday, day17 = high / low / close of the NY 17:00 day."""

    def __init__(self, bars, step=15, fetched=None):
        self.fetched = fetched
        self.ny16, self.day17, self.last_bar = {}, {}, {}
        for s, b in bars.items():
            b = b[~b.index.duplicated()].sort_index(); self.last_bar[s] = b.index[-1]
            k = (b.index.tz_convert(TZ['NY']) + pd.Timedelta(hours=7)).tz_localize(None).normalize()
            g = b.groupby(k).agg(h=('high', 'max'), l=('low', 'min'), c=('close', 'last')); self.day17[s] = g[g.index.dayofweek < 5]
            days = pd.bdate_range(k[0], k[-1]); end = b.index.as_unit('s').asi8 + step * 60
            t = (days + pd.Timedelta(hours=16)).tz_localize(TZ['NY']).tz_convert('UTC').as_unit('s').asi8
            i = np.searchsorted(end, t, side='right') - 1; ok = i >= 0; ok &= t <= end[-1] + 5 * 86400
            self.ny16[s] = pd.Series(np.where(ok, b.close.values[np.maximum(i, 0)], np.nan), days).dropna()

    def covers(self, day, cal):
        """True when these bars were fetched after the NY 17:00 close before `day` and reach into the last FX day before it."""
        p = day - dt.timedelta(1)
        while not cal.fx(p): p -= dt.timedelta(1)
        return self.fetched is not None and self.fetched >= at(day, 'NY', -420) + pd.Timedelta(minutes=5) and \
            all(self.last_bar[s] >= at(p, 'NY', 10 * 60) for s in SYMBOLS)


def signals(day, cal, T, n=260):
    """The numbers the price rules look at, from NY days before `day` only."""
    d = pd.Timestamp(day); cut = lambda x: x[x.index < d].iloc[-n:]
    P = {s: np.log(cut(T.ny16[s])) for s in ('USDJPY', 'EURUSD', 'GBPUSD', 'AUDUSD', 'EURJPY', 'EURGBP', 'EURAUD')}
    X = {'USD': P['EURUSD'] * 0.0, 'JPY': -P['USDJPY'], 'EUR': P['EURUSD'], 'GBP': P['GBPUSD'], 'AUD': P['AUDUSD']}

    def strength(cur, cb, k, w, nd=False):
        v = 0.0
        for c in cb:
            p = X[cur] - X[c]; m = p.diff(k)
            sd = m.rolling(w, min_periods=20).std().shift(1) if nd else p.diff().rolling(w, min_periods=20).std().shift(1) * k ** .5
            v = v + (m / sd).iloc[-1]
        return float(v / len(cb))
    out = dict(J=strength('GBP', ('USD', 'JPY', 'EUR'), 1, 60), K1=strength('JPY', ('EUR', 'GBP', 'AUD'), 3, 60, True), O=strength('USD', ('EUR',), 1, 90))
    out['K2'] = float(np.mean([(x.diff(3) / (x.diff().rolling(60).std().shift(1) * 3 ** .5)).iloc[-1] for x in (P['EURUSD'], P['EURJPY'], P['EURGBP'], P['EURAUD'])]))
    q = cut(T.ny16[NQ]); q = q[[x.date() not in cal.nyse for x in q.index]]
    out['lo20'] = bool(q.iloc[-1] <= q.iloc[-20:].min()); out['hi20'] = bool(q.iloc[-1] >= q.iloc[-20:].max()); out['m5'] = float((q.iloc[-1] / q.iloc[-6] - 1) * 100)
    nq = cut(T.day17[NQ].c); r = nq.pct_change(); out['z'] = float(r.iloc[-1] / r.iloc[-61:-1].std())
    a = nq[nq.index < d.replace(day=1)]; out['month_up'] = bool(nq.iloc[-1] > a.iloc[-1]) if len(a) else None
    uc = cut(T.day17['USDJPY'].c); out['uj5'] = float(uc.iloc[-1] / uc.iloc[-6] - 1)
    u = uc.reindex(pd.bdate_range(uc.index[0], d - pd.Timedelta(days=1))).ffill(); out['uj_down5'] = bool(u.iloc[-1] < u.iloc[-6])
    return out


def picks(day, cal, sig=None):
    """[(ea, symbol, side)] of a trade date. sig=None: only the rules that need no prices."""
    if not cal.fx(day): return []
    d = day; w = d.weekday(); back = cal.bank_back; B = cal.month(d.year, d.month); bank = [x for x in B if x not in cal.bank]
    T1, T2, T3 = B[-1], B[-2], B[-3]; ye = d.month == 12 and d.day >= 15; out = []; add = lambda ea, *q: out.extend((ea, s, k) for s, k in q)
    nx = (d.replace(day=28) + dt.timedelta(5)).replace(day=1)

    def moved(days):      # those calendar days, moved back to a bank day; a weekday 12/25 is dropped, not moved
        r = set()
        for y, m in ((d.year, d.month), (nx.year, nx.month)):
            for q in days:
                t = dt.date(y, m, q)
                if (m, q) == (12, 25) and t.weekday() < 5: continue
                r.add(back(t))
        return r
    fri = [dt.date(d.year, d.month, k) for k in range(1, 32) if _ok(d.year, d.month, k) and dt.date(d.year, d.month, k).weekday() == 4]
    isA = d in moved((10, 15, 20, 25)) or d == back(dt.date(d.year, 5, 5)); isus = d in cal.us_; isbank = d in cal.bank; g5 = d in moved((5, 10, 15, 20, 25))
    a2 = w == 2 and d in [x for x in B if x not in cal.nyse][-3:]
    prev = d - dt.timedelta(1); aft = False                  # the FX day after a US holiday
    while not aft:
        if prev in cal.us_: aft = True; break
        if cal.fx(prev): break
        prev -= dt.timedelta(1)
    if isA: add('A', ('USDJPY', 1))
    elif a2: add('A2', ('USDJPY', 1))
    if d in moved((20, 25)) or d == bank[-1]: add('B', ('USDJPY', -1))
    if w == 4 and d.day > 7 and d != fri[-1]: add('C', ('EURUSD', -1), ('GBPUSD', -1))
    if d == T2 and w != 4: add('E', ('USDCHF', -1))
    if isbank or isus: add('G1', ('USDJPY', -1))
    if aft: add('G2', ('USDJPY', 1))
    if d == max(x for x in B if x.weekday() == 4): add('G3', ('USDJPY', -1))
    if d == bank[-3]: add('G4', ('USDJPY', 1))
    if isus: add('G6', ('AUDUSD', 1))
    if sig is None: return out
    a4 = d.month == 12 and d.day >= 16 and d.day != 30 and not g5 and not isbank and sig['uj_down5']
    if a4: add('A4', ('USDJPY', 1))
    elif not isA and not a2 and w == 4 and any((d + dt.timedelta(k)).day % 5 == 0 for k in (3, 4)) and sig['uj5'] < 0: add('A3', ('USDJPY', 1))
    if d == T1 and sig['month_up'] is not None:
        k = 1 if sig['month_up'] else -1; add('D', ('GBPUSD', k), ('AUDUSD', k), ('USDCHF', -k))
        if k == 1: add('N2', ('GBPUSD', 1), ('AUDUSD', 1), ('USDCHF', -1), ('EURGBP', -1))
    z = sig['z']
    if z >= 1.5 and not isbank and not isus: add('G5', ('USDJPY', -1))
    if z <= -1.5 and not (aft or isbank or isus or g5 or d == T1): add('G5', ('USDJPY', 1))
    if abs(z) >= 2:
        k = -1 if z > 0 else 1; add('H', (NQ, k), *(() if w == 4 else (('USDJPY', k), ('USDCHF', k))))
    if sig['lo20']: add('F', ('EURUSD', -1), ('GBPUSD', -1), ('AUDUSD', -1))
    elif d == T3 or ye: add('F', ('EURUSD', -1), ('GBPUSD', -1))
    if w in (3, 4) and sig['O'] >= 1.75: add('O', ('EURUSD', -1))
    if sig['m5'] <= -5.1: add('N', ('GBPUSD', -1), ('AUDUSD', -1))
    if d.day >= 25 and sig['hi20']: add('L', ('GBPJPY', 1))
    if sig['J'] <= -.9: add('J', ('GBPUSD', -1))
    if w < 4 and sig['K1'] >= 1.4: add('K1', ('EURJPY', 1))
    if sig['K2'] >= 1: add('K2', ('EURJPY', -1))
    return out


def _ok(y, m, k):
    try: dt.date(y, m, k); return True
    except ValueError: return False


def orders(day, cal, sig=None):
    """Orders of the 23 rules with a fixed clock time (S is checked hour by hour, see s_check)."""
    out = []
    for ea, sym, side in picks(day, cal, sig):
        if sym == NQ: z, a, b = H_NQ
        else:
            z, a, b = TIMES[ea]
            if ea == 'A' and day.weekday() == 0: a = 430             # Monday: no market the evening before
        out.append(Order(ea, sym, side, at(day, z, a), at(day, z, b), day))
    return out


def atr14(T, sym, day):
    D_ = T.day17[sym]; D_ = D_[D_.index < pd.Timestamp(day)].iloc[-15:]; pc = D_.c.shift()
    tr = pd.concat([D_.h - D_.l, (D_.h - pc).abs(), (D_.l - pc).abs()], axis=1).max(axis=1); return float(tr.iloc[-14:].mean())


def s_check(day, sym, atr, price, now, limit=.9):
    """S: Tue-Thu, 08:00-15:00 London on the hour, the move of the last 3 hours >= 0.9 x ATR14 -> follow it. price(t) = last price at t (UTC).
    Returns the Order of the FIRST hour that qualifies up to `now` (None = nothing yet); only that first one may be traded."""
    if day.weekday() not in (1, 2, 3): return None
    for h in S_HOURS:
        t = at(day, 'LDN', h * 60)
        if t > now: return None
        a, b = price(t - pd.Timedelta(hours=3)), price(t)
        if a is None or b is None: continue
        if abs(b - a) >= limit * atr:
            return Order('S', sym, 1 if b > a else -1, t, min(t + S_HOLD, at(day, 'NY', S_LAST)), day)
    return None
