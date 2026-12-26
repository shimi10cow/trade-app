# 12/26: the page's bar times are Japan time; the M5 file here is MT5 server time + 6 h fixed. The server follows US daylight
# saving the European way as the page converts it (GMT+3 from the last Sunday of March to the last Sunday of October, GMT+2
# otherwise), so outside that summer the page time is 1 h later (checked against the page's own Dow points).
from datetime import datetime, timedelta
def _sun(y, m, k):      # k-th Sunday (k=-1: last)
    if k > 0: d = datetime(y, m, 1); d += timedelta(days=(6 - d.weekday()) % 7); return d + timedelta(weeks=k - 1)
    d = datetime(y, m + 1, 1) - timedelta(days=1); return d - timedelta(days=(d.weekday() + 1) % 7)
def usdst(t):
    x = datetime(1970, 1, 1) + timedelta(minutes=t); y = x.year
    s, e = _sun(y, 3, -1), _sun(y, 10, -1)
    return s <= x < e
def page_t(t): return t if usdst(t) else t + 60
