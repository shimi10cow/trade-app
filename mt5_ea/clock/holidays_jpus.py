"""Japanese public holidays and US market holidays, worked out from the law's own rules, so nothing is typed in every year.

  japan(y)  : 祝日法 (fixed days, happy Mondays, equinoxes by the astronomical formula, 振替休日, 国民の休日) + the one-off changes of 2019-2021
  us(y)     : New Year, MLK, Presidents, Memorial, Juneteenth (2022-), Independence, Labor, Thanksgiving, Christmas (as observed by the NYSE)
  good_friday(y)
A law change (a new or moved holiday) cannot be known from rules: official_japan() reads the Cabinet Office list once a week, and the
app can add / remove single days (config clock.holidays = {"add_jp": [...], "del_jp": [...], "add_us": [...], "del_us": [...]}).
Checked against the `holidays` package for 2010-2040 (tests/test_clock.py).
"""
import csv
import datetime as dt
import io
from functools import lru_cache

D = dt.date; ONE = dt.timedelta(1)
CAO_URL = 'https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv'


def nth(y, m, wd, n):
    d = D(y, m, 1); return d + dt.timedelta((wd - d.weekday()) % 7 + 7 * (n - 1))


def last_wd(y, m, wd):
    d = (D(y, m + 1, 1) if m < 12 else D(y + 1, 1, 1)) - ONE
    return d - dt.timedelta((d.weekday() - wd) % 7)


@lru_cache(None)
def japan(y):
    """{date: name} for 2000-2099."""
    k = y - 1980; spring = int(20.8431 + 0.242194 * k - k // 4); autumn = int(23.2488 + 0.242194 * k - k // 4)
    h = {D(y, 1, 1): '元日', nth(y, 1, 0, 2): '成人の日', D(y, 2, 11): '建国記念の日', D(y, 3, spring): '春分の日', D(y, 4, 29): '昭和の日',
         D(y, 5, 3): '憲法記念日', D(y, 5, 4): 'みどりの日', D(y, 5, 5): 'こどもの日', D(y, 9, autumn): '秋分の日', D(y, 11, 3): '文化の日',
         D(y, 11, 23): '勤労感謝の日', nth(y, 9, 0, 3): '敬老の日'}
    if y >= 2020: h[D(y, 2, 23)] = '天皇誕生日'
    elif y <= 2018: h[D(y, 12, 23)] = '天皇誕生日'
    if y == 2020: h.update({D(y, 7, 23): '海の日', D(y, 7, 24): 'スポーツの日', D(y, 8, 10): '山の日'})
    elif y == 2021: h.update({D(y, 7, 22): '海の日', D(y, 7, 23): 'スポーツの日', D(y, 8, 8): '山の日'})
    else:
        h[nth(y, 7, 0, 3)] = '海の日'; h[nth(y, 10, 0, 2)] = 'スポーツの日'
        if y >= 2016: h[D(y, 8, 11)] = '山の日'
    if y == 2019: h.update({D(y, 5, 1): '即位の日', D(y, 10, 22): '即位礼正殿の儀'})
    base = set(h)
    for d in sorted(base):                                  # 振替休日: a holiday on Sunday -> the next day that is not a holiday
        if d.weekday() == 6:
            s = d + ONE
            while s in base: s += ONE
            h[s] = '振替休日'
    for d in sorted(base):                                  # 国民の休日: a day between two holidays
        s = d + ONE
        if s not in h and s + ONE in base and s.weekday() != 6: h[s] = '国民の休日'
    return h


@lru_cache(None)
def us(y):
    h = {}
    def fixed(m, d, name):
        x = D(y, m, d)
        if x.weekday() == 6: x += ONE
        elif x.weekday() == 5:
            if (m, d) == (1, 1): return                     # the NYSE does not move a Saturday New Year to Friday
            x -= ONE
        h[x] = name
    fixed(1, 1, 'New Year'); fixed(7, 4, 'Independence'); fixed(12, 25, 'Christmas')
    if y >= 2022: fixed(6, 19, 'Juneteenth')
    h.update({nth(y, 1, 0, 3): 'MLK', nth(y, 2, 0, 3): 'Presidents', last_wd(y, 5, 0): 'Memorial', nth(y, 9, 0, 1): 'Labor', nth(y, 11, 3, 4): 'Thanksgiving'})
    return h


@lru_cache(None)
def good_friday(y):
    a, b, c = y % 19, y // 100, y % 100; d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l) // 451
    mo, da = divmod(h + l - 7 * m + 114, 31); return D(y, mo, da + 1) - dt.timedelta(2)


def parse_official(raw):
    """Cabinet Office CSV (Shift_JIS, 'YYYY/M/D,name') -> {date: name}."""
    out = {}
    for r in csv.reader(io.StringIO(raw.decode('cp932') if isinstance(raw, bytes) else raw)):
        try: out[dt.datetime.strptime(r[0].strip(), '%Y/%m/%d').date()] = r[1]
        except (ValueError, IndexError): continue
    return out


def official_japan(timeout=15):
    import requests
    r = requests.get(CAO_URL, timeout=timeout); r.raise_for_status(); return parse_official(r.content)


def differences(official):
    """Days that differ between the official list and the rules, for the years the official list covers: (missing in rules, extra in rules)."""
    if not official: return [], []
    a, b = set(), set()
    for y in {d.year for d in official}:
        if y < 2010: continue
        o = {d for d in official if d.year == y}; r = set(japan(y)); a |= o - r; b |= r - o
    return sorted(a), sorted(b)


class Calendar:
    """Business days as the 24 rules use them. bank = Japanese bank holidays, us_ = US holidays without Good Friday, nyse = with it."""

    def __init__(self, y0, y1, official=None, extra=None):
        ys = range(y0 - 1, y1 + 2); x = extra or {}; P = lambda k: {dt.date.fromisoformat(str(s)) for s in (x.get(k) or [])}
        jp = set().union(*(japan(y) for y in ys))
        for y in {d.year for d in (official or {})} & set(ys):   # the official list wins for the years it covers
            jp = {d for d in jp if d.year != y} | {d for d in official if d.year == y}
        jp = (jp | P('add_jp')) - P('del_jp')
        self.bank = jp | {D(y, 1, k) for y in ys for k in (1, 2, 3)} | {D(y, 12, 31) for y in ys}
        self.us_ = (set().union(*(us(y) for y in ys)) | P('add_us')) - P('del_us')
        self.nyse = self.us_ | {good_friday(y) for y in ys}
        self.fx = lambda d: d.weekday() < 5 and (d.month, d.day) not in ((1, 1), (12, 25))      # days FX trades

    def month(self, y, m):
        """FX days of a month."""
        d = D(y, m, 1); out = []
        while d.month == m:
            if self.fx(d): out.append(d)
            d += ONE
        return out

    def bank_back(self, d):
        """d, or the Japanese bank day before it."""
        while d in self.bank or not self.fx(d): d -= ONE
        return d
